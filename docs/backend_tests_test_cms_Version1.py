from services.cms import run_cms_proxy, latest_cms

def test_cms_proxy():
    run_cms_proxy()
    rows = latest_cms()
    assert len(rows) > 0
    assert "betas_json" in rows[0]