from footage_scout.credits import build
def test_bilingual_missing_and_escape(manifest):
    manifest["assets"][0]["tasl"]["title"] = "a\n# [x](http://e) <script>"
    t = build(manifest); assert "missing" in t and "素材署名" in t and "Footage credits" in t
    assert "\n# [x]" not in t and "<script>" not in t

def test_ai_disclosure(manifest):
    a = manifest["assets"][0]
    a["license"]["ai_use"] = "disclose_ai_modification"
    a["modifications"] = ["ai_edit: 降噪"]
    assert "已使用 AI 修改: 降噪" in build(manifest)

def test_nps_notice(manifest):
    assert "政府原作" not in build(manifest)
    manifest["assets"][0]["source_id"] = "nps"
    t = build(manifest)
    assert "政府原作" in t and "No claim to original U.S. Government works" in t
