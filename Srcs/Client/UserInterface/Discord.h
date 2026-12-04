#include "StdAfx.h"
#include "PythonCharacterManager.h"
#include "PythonBackground.h"
#include "PythonPlayer.h"
#include "PythonGuild.h"
#include "fmt/fmt.h"

namespace Discord
{
	constexpr auto DiscordClientID = "1274202344355139619";

	using DCDATA = std::pair<std::string, std::string>;

	inline void ReplaceStringInPlace(std::string& subject, const std::string& search,
		const std::string& replace) {
		size_t pos = 0;
		while ((pos = subject.find(search, pos)) != std::string::npos) {
			subject.replace(pos, search.length(), replace);
			pos += replace.length();
		}
	}
	inline void capitalizeWord(std::string& str)
	{
		bool canCapitalize = true;
		for (auto& c : str)
		{
			if (isalpha(c))
			{
				if (canCapitalize)
				{
					c = std::toupper(c);
					canCapitalize = false;
				}
			}
			else
				canCapitalize = true;
		}
	}

	/*NAME*/
	inline DCDATA GetNameData()
	{
		/*Map Name*/
		auto WarpName = std::string(CPythonBackground::Instance().GetWarpMapName());

		//atlasinfo.txt
		static const std::map<std::string, std::string> DCmapname{
			{ YMIR_STR("w2res2_map_a1"), "Shinso main city" },
			{ YMIR_STR("w2res2_map_b1"), YMIR_STR("Chunjo main city") },
			{ YMIR_STR("w2res2_map_c1"), YMIR_STR("Jinno main city") },
			{ "map_a2", "Valley" },
			{ "map_n_snowm_01", "Mount Sohan" },
			{ YMIR_STR("w2res2_map_darktowera1"), "Demons' Tower" },
			{ YMIR_STR("w2res2_map_monkeydungeon"), "Monkey Dungeon I" },
			{ YMIR_STR("w2res2_map_monkeydungeon_02"), "Monkey Dungeon II" },
			{ YMIR_STR("w2res2_map_monkeydungeon_03"), "Monkey Dungeon III" },
			{ YMIR_STR("w2res2_map_n_desert_01"), "The Desert" },
			{ YMIR_STR("w2res2_map_trent"), "Lungsam" },
			{ YMIR_STR("w2res2_map_trent02"), "Red Forest" },
			{ YMIR_STR("w2res2_map_arachniddngna"), "Spider Dungeon I" },
			{ YMIR_STR("w2res2_map_arachniddngna_02"), "Spider Dungeon II" },
			{ YMIR_STR("w2res2_map_c3"), YMIR_STR("Jinno city II") },
			{ YMIR_STR("w2res2_map_b3"), YMIR_STR("Chunjo city II") },
			{ YMIR_STR("w2res2_map_a3"), "Shinso city II" },
			{ YMIR_STR("w2res2_map_tmplea"), "Hwang Temple" },
		};

		if (!DCmapname.count(WarpName))
		{
			ReplaceStringInPlace(WarpName, "season1/", "");
			ReplaceStringInPlace(WarpName, "season2/", "");
			ReplaceStringInPlace(WarpName, YMIR_STR("w2res2_map_"), "");
			ReplaceStringInPlace(WarpName, YMIR_STR("w2res2_"), "");
			ReplaceStringInPlace(WarpName, "plechito_", "");
			ReplaceStringInPlace(WarpName, "_", " ");
			capitalizeWord(WarpName);
		}
		auto MapName = "Location: " + (DCmapname.count(WarpName) ? DCmapname.at(WarpName) : WarpName);

		/*CH Name*/
		std::string GuildName;
		CPythonGuild::Instance().GetGuildName(CPythonPlayer::Instance().GetGuildID(), &GuildName);
		auto CHName = fmt::format("{} Lv{} {}", CPythonPlayer::Instance().GetName(), CPythonPlayer::Instance().GetStatus(POINT_LEVEL), GuildName);

		return { MapName, CHName };
	}

	/*RACE*/
	inline DCDATA GetRaceData()
	{
		auto pInstance = CPythonCharacterManager::Instance().GetMainInstancePtr();
		if (!pInstance)
			return { "","" };

		auto RACENUM = pInstance->GetRace();

		/*Image*/
		auto RaceImage = "race_" + std::to_string(RACENUM);

		/*Name*/
		auto RaceName = "Warrior";
		switch (RACENUM)
		{
		case NRaceData::JOB_ASSASSIN:
		case NRaceData::JOB_ASSASSIN + 4:
			RaceName = "Ninja";
			break;
		case NRaceData::JOB_SURA:
		case NRaceData::JOB_SURA + 4:
			RaceName = "Sura";
			break;
		case NRaceData::JOB_SHAMAN:
		case NRaceData::JOB_SHAMAN + 4:
			RaceName = "Shaman";
			break;
#if defined(ENABLE_WOLFMAN_CHARACTER)
		case NRaceData::JOB_WOLFMAN + 4:
			RaceName = "Lycan";
#endif
		}
		return { RaceImage , RaceName };
	}

	/*EMPIRE*/
	inline DCDATA GetEmpireData()
	{
		auto pInstance = CPythonCharacterManager::Instance().GetMainInstancePtr();
		if (!pInstance)
			return { "","" };

		auto EmpireID = pInstance->GetEmpireID();

		/*Image*/
		auto EmpireImage = "empire_" + std::to_string(EmpireID);

		/*Name*/
		auto EmpireName = YMIR_STR("Shinsoo");
		switch (EmpireID)
		{
		case 2:
			EmpireName = YMIR_STR("Chunjo");
			break;
		case 3:
			EmpireName = YMIR_STR("Jinno");
		}
		return { EmpireImage, EmpireName };
	}
}

