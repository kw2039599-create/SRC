#
# Mobile character window: the "hero stage" (Android / iOS only).
#
# A live 3D model of the player's own character, standing on a lit stage next to the character
# drawer (uiCharacter.py). The model wears the current equipment, can be turned with a finger
# (with a little inertia), shows attack combos and the learned skills, and can be zoomed.
#
# All pictures are in mobileui/char/ (drawn for this client). The PC build never imports this file.
#

import app
import ui
import grp
import wndMgr
import net
import player
import item
import chr
import dbg
import math
import localeInfo

try:
	import renderTarget
except ImportError:
	renderTarget = None

try:
	import mobileInput
except ImportError:
	mobileInput = None

ASSET_PATH = "mobileui/char/"
RENDER_INDEX = 23					# own render target (the item preview of uiRenderTarget.py uses 1)

MIN_AREA_WIDTH = 250				# narrower than this: no stage
STAGE_MARGIN = 14
STAGE_ASPECT = 0.80					# width / height at most

ZOOM_STEP_MIN = 1					# camera distance = 500 + 500 * step
ZOOM_STEP_MAX = 5
ZOOM_STEP_DEFAULT = 3
CAMERA_PITCH_DEFAULT = -35.0		# -50 (eye level) ... +50 (from above)

YAW_PER_PIXEL = 0.55
PITCH_PER_PIXEL = 0.12
INERTIA_DAMPING = 4.0
RESET_SPEED = 9.0

COMBO_STEP_SECONDS = 0.58
AUTO_SHOW_FIRST = 0.9				# first attack after the window opens
AUTO_SHOW_EVERY = 6.0
AUTO_SHOW_AFTER_TOUCH = 8.0
EQUIPMENT_POLL_SECONDS = 1.0

# cp1256
TEXT_ATTACK = "\xe5\xcc\xe6\xe3"
TEXT_SKILL = "\xe3\xe5\xc7\xd1\xc9"
TEXT_HINT = "\xc7\xd3\xcd\xc8 \xe1\xca\xcf\xe6\xed\xd1 \xc7\xe1\xd4\xce\xd5\xed\xc9"
JOB_NAMES = (
	"\xe3\xcd\xc7\xd1\xc8",
	"\xe4\xed\xe4\xcc\xc7",
	"\xd3\xe6\xd1\xc7",
	"\xd4\xc7\xe3\xc7\xe4",
	"\xe3\xd3\xca\xd0\xc6\xc8",
)

COLOR_GOLD = 0xFFD6A34A
COLOR_GOLD_DARK = 0xFF6B5630


_NATIVE_GRADIENT = hasattr(grp, "RenderGradationBar")

def SetPositionLTR(widget, parent, x, y):
	# right-to-left locales can shift children; put them where they are meant to be
	widget.SetPosition(int(x), int(y))
	try:
		actual = widget.GetGlobalPosition()[0] - parent.GetGlobalPosition()[0]
		if abs(actual - int(x)) > 2:
			widget.SetPosition(int(2 * int(x) - actual), int(y))
	except:
		pass

def GradientBar(x, y, width, height, top, bottom, steps = 8):
	# vertical colour gradient out of a few bars; top / bottom are (r, g, b, a) with 0..1 values
	if width <= 0 or height <= 0:
		return
	if _NATIVE_GRADIENT:
		# one smooth draw call instead of a stack of bars
		grp.RenderGradationBar(int(x), int(y), int(width), int(height), grp.GenerateColor(top[0], top[1], top[2], top[3]), grp.GenerateColor(bottom[0], bottom[1], bottom[2], bottom[3]))
		return
	steps = max(1, min(int(steps), int(height)))
	stripHeight = float(height) / steps
	for i in xrange(steps):
		t = (i + 0.5) / steps
		grp.SetColor(grp.GenerateColor(
			top[0] + (bottom[0] - top[0]) * t, top[1] + (bottom[1] - top[1]) * t,
			top[2] + (bottom[2] - top[2]) * t, top[3] + (bottom[3] - top[3]) * t))
		y0 = int(y + i * stripHeight)
		y1 = int(y + (i + 1) * stripHeight)
		grp.RenderBar(int(x), y0, int(width), max(1, y1 - y0))

def GradientBarHorizontal(x, y, width, height, left, right, steps = 10):
	if width <= 0 or height <= 0:
		return
	steps = max(1, min(int(steps), int(width)))
	stripWidth = float(width) / steps
	for i in xrange(steps):
		t = (i + 0.5) / steps
		grp.SetColor(grp.GenerateColor(
			left[0] + (right[0] - left[0]) * t, left[1] + (right[1] - left[1]) * t,
			left[2] + (right[2] - left[2]) * t, left[3] + (right[3] - left[3]) * t))
		x0 = int(x + i * stripWidth)
		x1 = int(x + (i + 1) * stripWidth)
		grp.RenderBar(x0, int(y), max(1, x1 - x0), int(height))

def GetSkillMotion(skillIndex):
	# the motion a skill of the two skill groups plays (0 = none)
	base = getattr(chr, "MOTION_SKILL", 50)
	if skillIndex >= 170 and skillIndex <= 175:
		return base + (skillIndex - 170) + 1		# wolfman
	if skillIndex >= 1 and skillIndex <= 111:
		offset = ((skillIndex - 1) % 30) + 1
		if (1 <= offset <= 6) or (16 <= offset <= 21):
			return base + offset
	return 0


def MakeImage(parent, fileName):
	image = ui.ExpandedImageBox()
	image.SetParent(parent)
	image.AddFlag("ltr")
	image.AddFlag("not_pick")
	try:
		image.LoadImage(ASSET_PATH + fileName)
	except:
		pass
	image.Show()
	return image

def MakeText(parent, color, large = False):
	text = ui.TextLine()
	text.SetParent(parent)
	text.AddFlag("ltr")
	text.AddFlag("not_pick")
	if large and hasattr(localeInfo, "UI_DEF_FONT_LARGE"):
		text.SetFontName(localeInfo.UI_DEF_FONT_LARGE)
	text.SetPackedFontColor(color)
	text.SetOutline()
	text.SetHorizontalAlignCenter()
	text.SetVerticalAlignCenter()
	text.Show()
	return text


class StageButton(ui.Window):
	# round button: springs when pressed, optional soft pulsing glow
	BASE_SIZE = 72
	GLOW_SIZE = 96
	ICON_SIZE = 40

	def __init__(self, parent, iconFile, size, glow = False):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("ltr")
		self.SetSize(size, size)
		self.size = size
		self.event = None
		self.pressTime = -100.0
		self.held = False
		self.glow = None
		if glow:
			self.glow = MakeImage(self, "btn_glow.tga")
		self.base = MakeImage(self, "btn_base.tga")
		self.icon = MakeImage(self, iconFile)
		self.lastScale = -1.0
		self.lastGlow = -1.0
		self.Animate(app.GetTime())
		self.Show()

	def __del__(self):
		ui.Window.__del__(self)

	def SetEvent(self, event):
		self.event = event

	def OnMouseLeftButtonDown(self):
		self.held = True
		self.pressTime = app.GetTime()
		return True

	def OnMouseLeftButtonUp(self):
		wasHeld = self.held
		self.held = False
		self.pressTime = app.GetTime()
		if wasHeld and self.event:
			self.event()
		return True

	def __Place(self, image, imageSize, scale):
		image.SetScale(scale, scale)
		offset = (self.size - imageSize * scale) / 2.0
		SetPositionLTR(image, self, offset, offset)

	def Animate(self, now):
		# pressed: a little smaller; released: springs back with a small overshoot
		if self.held:
			if mobileInput and hasattr(mobileInput, "IsUiTouchDown"):
				try:
					if not mobileInput.IsUiTouchDown():
						self.held = False
						self.pressTime = now
				except:
					pass
		if self.held:
			k = 0.9
		else:
			t = now - self.pressTime
			if t < 0.0 or t > 0.35:
				k = 1.0
			else:
				k = 1.0 + 0.1 * math.sin(t / 0.35 * math.pi) * (1.0 - t / 0.35) - 0.1 * max(0.0, 1.0 - t / 0.08)

		if abs(k - self.lastScale) > 0.002:
			self.lastScale = k
			unit = float(self.size) / self.BASE_SIZE
			self.__Place(self.base, self.BASE_SIZE, unit * k)
			self.__Place(self.icon, self.ICON_SIZE, unit * k)
			if self.glow:
				self.__Place(self.glow, self.GLOW_SIZE, unit * k)

		if self.glow:
			alpha = 0.45 + 0.4 * (0.5 + 0.5 * math.sin(now * 2.6))
			if self.held:
				alpha = 1.0
			if abs(alpha - self.lastGlow) > 0.02:
				self.lastGlow = alpha
				self.glow.SetAlpha(alpha)


class _StageRoot(ui.Window):
	# frame of the stage; also keeps taps on the stage from closing the drawer
	def __init__(self, parent):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("ltr")

	def __del__(self):
		ui.Window.__del__(self)

	def OnMouseLeftButtonDown(self):
		return True

	def OnMouseLeftButtonUp(self):
		return True

	def OnRender(self):
		(x, y) = self.GetGlobalPosition()
		width = self.GetWidth()
		height = self.GetHeight()
		# soft shadow, then a double gold line
		for i in xrange(4):
			grp.SetColor(grp.GenerateColor(0.0, 0.0, 0.0, 0.10 + 0.06 * i))
			grp.RenderBar(x - 8 + i * 2, y - 8 + i * 2, width + 16 - i * 4, height + 16 - i * 4)
		grp.SetColor(0xFF07080C)
		grp.RenderBar(x, y, width, height)
		grp.SetColor(COLOR_GOLD_DARK)
		grp.RenderBox(x, y, width - 1, height - 1)
		grp.SetColor(COLOR_GOLD)
		grp.RenderBox(x + 2, y + 2, width - 5, height - 5)


class _ModelView(ui.RenderTarget):
	def __init__(self, parent, stage):
		from _weakref import proxy
		ui.RenderTarget.__init__(self)
		self.SetParent(parent)
		self.AddFlag("ltr")
		self.stage = proxy(stage)

	def __del__(self):
		ui.RenderTarget.__del__(self)

	def OnMouseLeftButtonDown(self):
		try:
			self.stage.OnDragStart()
		except:
			pass
		return True

	def OnMouseLeftButtonUp(self):
		try:
			self.stage.OnDragEnd()
		except:
			pass
		return True


class _Shade(ui.Window):
	# darkens the top and the bottom of the picture so the texts and buttons read well
	def __init__(self, parent):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("ltr")
		self.AddFlag("not_pick")

	def __del__(self):
		ui.Window.__del__(self)

	def OnRender(self):
		(x, y) = self.GetGlobalPosition()
		width = self.GetWidth()
		height = self.GetHeight()
		GradientBar(x, y, width, 90, (0.0, 0.0, 0.0, 0.55), (0.0, 0.0, 0.0, 0.0), 9)
		GradientBar(x, y + height - 150, width, 150, (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.7), 12)


class HeroStage(object):
	def __init__(self, parent):
		self.parent = parent
		self.root = None
		self.view = None
		self.buttons = []
		self.size = (0, 0)
		self.opened = False
		self.created = False
		self.failed = (renderTarget is None)
		self.race = -1
		self.equipment = None
		self.yaw = 0.0
		self.pitch = CAMERA_PITCH_DEFAULT
		self.zoomStep = ZOOM_STEP_DEFAULT
		self.dragging = False
		self.dragPos = (0, 0)
		self.velocity = 0.0
		self.resetting = False
		self.lastTime = app.GetTime()
		self.queue = []
		self.nextAuto = 0.0
		self.autoIndex = 0
		self.skillCursor = 0
		self.nextPoll = 0.0
		self.identity = None
		self.hintVisible = True
		self.shade = None
		self.plate = None
		self.nameText = None
		self.infoText = None
		self.hintText = None
		self.labels = []
		self.corners = []

	def __del__(self):
		pass

	def Destroy(self):
		self.Close()
		self.buttons = []
		self.view = None
		self.shade = None
		self.plate = None
		self.nameText = None
		self.infoText = None
		self.hintText = None
		self.labels = []
		self.corners = []
		if self.root:
			self.root.Hide()
		self.root = None
		self.parent = None

	# ------------------------------------------------------------------ open / close

	def Open(self, drawerWidth):
		# drawerWidth: width of the character drawer; the stage takes the free part of the screen
		if self.failed or not self.parent:
			return
		if not self.root:
			try:
				screenHeight = wndMgr.GetScreenHeight()
				areaWidth = wndMgr.GetScreenWidth() - drawerWidth
				if areaWidth < MIN_AREA_WIDTH:
					return
				height = screenHeight - 2 * STAGE_MARGIN
				width = min(areaWidth - 2 * STAGE_MARGIN, int(height * STAGE_ASPECT))
				self.__Build(int(width), int(height))
				self.root.Hide()
				self.__RefreshModel(True)
				self.__RefreshIdentity()
			except Exception, e:
				self.failed = True
				dbg.TraceError("uiMobileCharStage.Open: %s" % str(e))
				if self.root:
					self.root.Hide()
				return
		self.opened = True
		now = app.GetTime()
		self.lastTime = now
		self.queue = []
		self.nextAuto = now + AUTO_SHOW_FIRST
		self.nextPoll = 0.0
		self.dragging = False
		self.velocity = 0.0
		if self.created and not self.failed:
			renderTarget.SetVisibility(RENDER_INDEX, True)

	def Close(self):
		self.opened = False
		self.dragging = False
		self.queue = []
		if self.created and renderTarget:
			try:
				renderTarget.SetVisibility(RENDER_INDEX, False)
			except:
				pass
		if self.root:
			self.root.Hide()

	def IsUsable(self):
		return not self.failed

	# ------------------------------------------------------------------ building

	def __Build(self, width, height):
		self.size = (width, height)
		root = _StageRoot(self.parent)
		root.SetSize(width, height)
		self.root = root

		view = _ModelView(root, self)
		view.SetSize(width - 8, height - 8)
		SetPositionLTR(view, root, 4, 4)
		view.Show()
		self.view = view

		renderTarget.CreateRenderTarget(RENDER_INDEX, width - 8, height - 8)
		if hasattr(renderTarget, "SetRotation"):
			renderTarget.SetRotation(RENDER_INDEX, False)
		if hasattr(renderTarget, "SetBackground"):
			renderTarget.SetBackground(RENDER_INDEX, ASSET_PATH + "stage_bg.tga")
		view.SetRenderTarget(RENDER_INDEX)
		self.created = True

		shade = _Shade(root)
		shade.SetSize(width - 8, height - 8)
		SetPositionLTR(shade, root, 4, 4)
		shade.Show()
		self.shade = shade

		# name plate
		plateWidth = width - 36
		plate = MakeImage(root, "nameplate.tga")
		plate.SetScale(plateWidth / 256.0, 1.0)
		SetPositionLTR(plate, root, 18, 12)
		self.plate = plate
		self.nameText = MakeText(root, 0xFFFFFFFF, True)
		SetPositionLTR(self.nameText, root, width / 2, 30)
		self.infoText = MakeText(root, 0xFFFFE082)
		SetPositionLTR(self.infoText, root, width / 2, 52)

		self.corners = []
		for (name, x, y) in (("corner_tl.tga", 0, 0), ("corner_tr.tga", width - 48, 0),
			("corner_bl.tga", 0, height - 48), ("corner_br.tga", width - 48, height - 48)):
			corner = MakeImage(root, name)
			SetPositionLTR(corner, root, x, y)
			self.corners.append(corner)

		# buttons
		centerX = width / 2
		rowY = height - 98
		self.buttons = []
		self.labels = []

		attack = StageButton(root, "ic_attack.tga", 72, True)
		SetPositionLTR(attack, root, centerX - 36, rowY)
		attack.SetEvent(self.OnClickAttack)
		skill = StageButton(root, "ic_skill.tga", 56)
		SetPositionLTR(skill, root, centerX + 52, rowY + 10)
		skill.SetEvent(self.OnClickSkill)
		reset = StageButton(root, "ic_reset.tga", 56)
		SetPositionLTR(reset, root, centerX - 108, rowY + 10)
		reset.SetEvent(self.OnClickReset)
		zoomIn = StageButton(root, "ic_zoom_in.tga", 46)
		SetPositionLTR(zoomIn, root, width - 62, height / 2 - 52)
		zoomIn.SetEvent(self.OnClickZoomIn)
		zoomOut = StageButton(root, "ic_zoom_out.tga", 46)
		SetPositionLTR(zoomOut, root, width - 62, height / 2 + 6)
		zoomOut.SetEvent(self.OnClickZoomOut)
		self.buttons = [attack, skill, reset, zoomIn, zoomOut]

		for (text, x, y) in ((TEXT_ATTACK, centerX, rowY + 82), (TEXT_SKILL, centerX + 80, rowY + 76)):
			label = MakeText(root, 0xFFE6DFD3)
			label.SetText(text)
			SetPositionLTR(label, root, x, y)
			self.labels.append(label)

		self.hintText = MakeText(root, 0xFFB5B2AC)
		self.hintText.SetText(TEXT_HINT)
		SetPositionLTR(self.hintText, root, centerX, rowY - 16)

	# ------------------------------------------------------------------ model

	def __GetEquipment(self):
		armor = player.GetItemIndex(item.EQUIPMENT_BODY)
		weapon = player.GetItemIndex(item.EQUIPMENT_WEAPON)
		acce = 0
		hair = 0
		try:
			costume = player.GetItemIndex(item.COSTUME_SLOT_BODY)
			if costume:
				armor = costume
			if hasattr(item, "COSTUME_SLOT_WEAPON"):
				costume = player.GetItemIndex(item.COSTUME_SLOT_WEAPON)
				if costume:
					weapon = costume
			acce = player.GetItemIndex(getattr(item, "COSTUME_SLOT_ACCE", 20))
			hairItem = player.GetItemIndex(item.COSTUME_SLOT_HAIR)
			if hairItem:
				item.SelectItem(hairItem)
				hair = item.GetValue(3)
		except:
			pass
		return (armor, weapon, hair, acce)

	def __ApplyCamera(self):
		# the client keeps its own pitch / zoom: drive them to known values
		renderTarget.RotateEyeAroundTarget(RENDER_INDEX, 200.0, 0.0)
		renderTarget.RotateEyeAroundTarget(RENDER_INDEX, self.pitch - 50.0, 0.0)
		renderTarget.Zoom(RENDER_INDEX, -100)
		renderTarget.Zoom(RENDER_INDEX, self.zoomStep)

	def __RefreshModel(self, force = False):
		race = net.GetMainActorRace()
		equipment = self.__GetEquipment()
		if force or race != self.race:
			self.race = race
			self.equipment = None
			self.yaw = 0.0
			self.velocity = 0.0
			self.resetting = False
			renderTarget.SelectModel(RENDER_INDEX, race)
			renderTarget.SetVisibility(RENDER_INDEX, True)
			self.__ApplyCamera()
		if equipment != self.equipment:
			self.equipment = equipment
			renderTarget.SetVisibility(RENDER_INDEX, True)
			renderTarget.SetArmor(RENDER_INDEX, equipment[0])
			renderTarget.SetWeapon(RENDER_INDEX, equipment[1])
			renderTarget.SetHair(RENDER_INDEX, equipment[2])
			if hasattr(renderTarget, "SetAcce"):
				renderTarget.SetAcce(RENDER_INDEX, equipment[3])

	def __RefreshIdentity(self):
		name = player.GetName() or ""
		level = max(1, player.GetStatus(player.LEVEL))
		race = net.GetMainActorRace()
		try:
			job = chr.RaceToJob(race)
		except:
			job = (race % 4) if race < 8 else 4
		identity = (name, level, job)
		if identity == self.identity:
			return
		self.identity = identity
		self.nameText.SetText(name)
		jobName = JOB_NAMES[job] if 0 <= job < len(JOB_NAMES) else ""
		self.infoText.SetText("Lv. %d   |   %s" % (level, jobName))

	# ------------------------------------------------------------------ motions

	def __Play(self, motion):
		if motion and hasattr(renderTarget, "SetMotionIndex"):
			renderTarget.SetMotionIndex(RENDER_INDEX, int(motion))

	def __QueueCombo(self, now):
		first = getattr(chr, "MOTION_COMBO_ATTACK_1", 14)
		count = 3
		if self.equipment and not self.equipment[1]:
			count = 2								# bare hands
		self.queue = [(now + i * COMBO_STEP_SECONDS, first + i) for i in xrange(count)]

	def __QueueSkill(self, now):
		motions = []
		for slot in xrange(1, 7):
			try:
				skillIndex = player.GetSkillIndex(slot)
				if skillIndex and (player.GetSkillLevel(slot) > 0 or player.GetSkillGrade(slot) > 0):
					motion = GetSkillMotion(skillIndex)
					if motion:
						motions.append(motion)
			except:
				pass
		if not motions:
			self.__QueueCombo(now)
			return
		self.queue = [(now, motions[self.skillCursor % len(motions)])]
		self.skillCursor += 1

	def OnClickAttack(self):
		now = app.GetTime()
		self.__QueueCombo(now)
		self.nextAuto = now + AUTO_SHOW_AFTER_TOUCH

	def OnClickSkill(self):
		now = app.GetTime()
		self.__QueueSkill(now)
		self.nextAuto = now + AUTO_SHOW_AFTER_TOUCH

	def OnClickReset(self):
		self.resetting = True
		self.velocity = 0.0
		if self.pitch != CAMERA_PITCH_DEFAULT or self.zoomStep != ZOOM_STEP_DEFAULT:
			self.pitch = CAMERA_PITCH_DEFAULT
			self.zoomStep = ZOOM_STEP_DEFAULT
			self.__ApplyCamera()
		self.__Play(getattr(chr, "MOTION_WAIT", 1))
		self.queue = []
		self.nextAuto = app.GetTime() + AUTO_SHOW_AFTER_TOUCH

	def OnClickZoomIn(self):
		if self.zoomStep > ZOOM_STEP_MIN:
			self.zoomStep -= 1
			renderTarget.Zoom(RENDER_INDEX, -1)

	def OnClickZoomOut(self):
		if self.zoomStep < ZOOM_STEP_MAX:
			self.zoomStep += 1
			renderTarget.Zoom(RENDER_INDEX, 1)

	# ------------------------------------------------------------------ turning with a finger

	def OnDragStart(self):
		self.dragging = True
		self.resetting = False
		self.velocity = 0.0
		self.dragPos = wndMgr.GetMousePosition()
		self.nextAuto = app.GetTime() + AUTO_SHOW_AFTER_TOUCH
		if self.hintVisible and self.hintText:
			self.hintVisible = False
			self.hintText.Hide()

	def OnDragEnd(self):
		self.dragging = False

	def __Rotate(self, pitchDelta, yawDelta):
		newPitch = max(-50.0, min(50.0, self.pitch + pitchDelta))
		pitchDelta = newPitch - self.pitch
		self.pitch = newPitch
		self.yaw += yawDelta
		renderTarget.RotateEyeAroundTarget(RENDER_INDEX, float(pitchDelta), float(yawDelta))

	def __UpdateTurning(self, elapsed):
		if self.dragging:
			touching = True
			if mobileInput and hasattr(mobileInput, "IsUiTouchDown"):
				try:
					touching = bool(mobileInput.IsUiTouchDown())
				except:
					touching = True
			if not touching:
				self.dragging = False
			else:
				(x, y) = wndMgr.GetMousePosition()
				dx = x - self.dragPos[0]
				dy = y - self.dragPos[1]
				self.dragPos = (x, y)
				if dx or dy:
					yawDelta = dx * YAW_PER_PIXEL
					self.__Rotate(dy * PITCH_PER_PIXEL, yawDelta)
					if elapsed > 0.0:
						self.velocity = self.velocity * 0.6 + (yawDelta / elapsed) * 0.4
				else:
					self.velocity *= 0.8
				return

		if self.resetting:
			# turn back to the front the short way round
			rest = ((self.yaw + 180.0) % 360.0) - 180.0
			self.yaw = rest
			step = -rest * min(1.0, elapsed * RESET_SPEED)
			if abs(rest) < 0.5:
				step = -rest
				self.resetting = False
			if step:
				self.__Rotate(0.0, step)
			return

		if abs(self.velocity) > 3.0:
			# keeps turning a little after the finger has left
			self.velocity = max(-720.0, min(720.0, self.velocity))
			self.__Rotate(0.0, self.velocity * elapsed)
			self.velocity *= math.exp(-INERTIA_DAMPING * elapsed)
		else:
			self.velocity = 0.0

	# ------------------------------------------------------------------ every frame

	def Layout(self, drawerWidth, progress):
		# called by the character drawer while it draws; progress 0 (closed) .. 1 (open)
		if self.failed or not self.opened or not self.root or not self.parent:
			return
		try:
			(width, height) = self.size
			areaWidth = wndMgr.GetScreenWidth() - drawerWidth
			finalX = drawerWidth + (areaWidth - width) / 2
			x = finalX + int((1.0 - progress) * (areaWidth + 24))
			SetPositionLTR(self.root, self.parent, x, STAGE_MARGIN)
			if not self.root.IsShow():
				self.root.Show()
		except Exception, e:
			self.__Fail("Layout", e)

	def Update(self):
		# called every frame by the character window while it is open
		if self.failed or not self.opened or not self.root:
			return
		try:
			self.__Update()
		except Exception, e:
			self.__Fail("Update", e)

	def __Fail(self, where, e):
		self.failed = True
		dbg.TraceError("uiMobileCharStage.%s: %s" % (where, str(e)))
		try:
			self.Close()
		except:
			pass

	def __Update(self):
		now = app.GetTime()
		elapsed = max(0.0, min(0.1, now - self.lastTime))
		self.lastTime = now

		if now >= self.nextPoll:
			self.nextPoll = now + EQUIPMENT_POLL_SECONDS
			self.__RefreshModel()
			self.__RefreshIdentity()

		self.__UpdateTurning(elapsed)

		# attack / skill show
		while self.queue and self.queue[0][0] <= now:
			(when, motion) = self.queue.pop(0)
			self.__Play(motion)
		if now >= self.nextAuto and not self.dragging and not self.queue:
			self.nextAuto = now + AUTO_SHOW_EVERY
			if self.autoIndex % 2 == 0:
				self.__QueueCombo(now)
			else:
				self.__QueueSkill(now)
			self.autoIndex += 1

		for button in self.buttons:
			button.Animate(now)
