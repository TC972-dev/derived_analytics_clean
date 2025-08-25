from core.config_extended import settings

def score_confidence(sources: int, rmse: float, jump: float, stale: bool) -> tuple[str,list[str]]:
    factors=[]
    level="high"
    if sources < settings.CONF.multi_source_min:
        level="medium"; factors.append("few_sources")
    if rmse > settings.CONF.rmse_warn:
        level="medium"; factors.append("rmse_warn")
    if rmse > settings.CONF.rmse_crit:
        level="low"; factors.append("rmse_high")
    if jump > settings.CONF.jump_warn:
        level="medium"; factors.append("jump_warn")
    if jump > settings.CONF.jump_crit:
        level="low"; factors.append("jump_high")
    if stale:
        level="low"; factors.append("stale")
    return level,factors