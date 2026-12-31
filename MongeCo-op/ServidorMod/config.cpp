class CfgPatches
{
	class MongeCoop_ExpansionNeutrality
	{
		requiredAddons[] = {"DayZExpansion_AI_Scripts"};
	};
};

class CfgMods
{
	class MongeCoop_ExpansionNeutrality
	{
		type = "mod";
		dependencies[] = {"World"};
		class defs
		{
			class worldScriptModule
			{
				value = "";
				files[] = {"MongeCoop_ExpansionNeutrality/scripts/4_World"};
			};
		};
	};
};
