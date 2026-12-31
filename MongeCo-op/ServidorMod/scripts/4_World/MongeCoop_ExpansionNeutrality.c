modded class eAIBase
{
	protected bool MongeIsRaiders(eAIBase otherAI)
	{
		eAIGroup ourGroup = GetGroup();
		eAIGroup theirGroup = otherAI.GetGroup();
		if (!ourGroup || !theirGroup)
			return false;

		eAIFaction ourFaction = ourGroup.GetFaction();
		eAIFaction theirFaction = theirGroup.GetFaction();
		if (!ourFaction || !theirFaction)
			return false;

		return ourFaction.Type() == eAIFactionRaiders || theirFaction.Type() == eAIFactionRaiders;
	}

	override bool PlayerIsEnemy(EntityAI other, bool track = false, out bool isPlayerMoving = false, out bool friendly = false, out bool targeted = false)
	{
		eAIBase otherAI;
		if (Class.CastTo(otherAI, other) && MongeIsRaiders(otherAI))
		{
			friendly = true;
			targeted = false;
			return false;
		}

		return super.PlayerIsEnemy(other, track, isPlayerMoving, friendly, targeted);
	}

	override void eAI_OnNoiseEvent(EntityAI source, vector position, float lifetime, eAINoiseParams params, float strengthMultiplier)
	{
		eAIBase sourceAI;
		if (source && Class.CastTo(sourceAI, source.GetHierarchyRoot()) && MongeIsRaiders(sourceAI))
			return;

		super.eAI_OnNoiseEvent(source, position, lifetime, params, strengthMultiplier);
	}
}
