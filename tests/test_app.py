"""Streamlit entegrasyon (duman) testleri — her sayfa istisnasız çalışmalı."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
PAGES = sorted((ROOT / "app" / "pages").glob("*.py"))
TIMEOUT = 90


def run(path: Path) -> AppTest:
    return AppTest.from_file(str(path), default_timeout=TIMEOUT).run()


def page(prefix: str) -> Path:
    return next(p for p in PAGES if p.name.startswith(prefix))


def test_all_pages_discovered():
    assert len(PAGES) == 14  # 02 … 15


@pytest.mark.parametrize("path", [ROOT / "app" / "main.py", *PAGES], ids=lambda p: p.name)
def test_page_runs_without_exception(path):
    at = run(path)
    assert not at.exception, [e.value for e in at.exception]


def test_predict_observe_flow():
    at = run(page("02_"))
    at.radio(key="pred_tg-akim-1").set_value("2 katına çıkar").run()
    at.button(key="pred_btn_tg-akim-1").click().run()
    assert not at.exception
    assert at.session_state["answered_predictions"]["tg-akim-1"] is True
    events = at.session_state["events"]
    assert events[-1]["tur"] == "tahmin" and events[-1]["dogru"] is True


def test_wrong_prediction_is_recorded_as_wrong():
    at = run(page("02_"))
    at.radio(key="pred_tg-akim-3").set_value("120 A").run()
    at.button(key="pred_btn_tg-akim-3").click().run()
    assert at.session_state["answered_predictions"]["tg-akim-3"] is False


def test_button_disabled_until_choice():
    at = run(page("02_"))
    assert at.button(key="pred_btn_tg-akim-1").disabled


def test_circuit_mode_switch():
    at = run(page("03_"))
    at.radio(key="ohm_mode").set_value("Seri / paralel devre").run()
    assert not at.exception
    at.radio(key="sp_kind").set_value("paralel").run()
    assert not at.exception


def test_lorentz_with_electric_field():
    at = run(page("11_"))
    at.radio(key="lz_mode").set_value("E ve B (hız seçici)").run()
    assert not at.exception
    at.radio(key="lz_who").set_value("Elektron (−)").run()
    assert not at.exception


def test_faraday_lenz_logic_in_ui():
    at = run(page("12_"))
    at.radio(key="lz_b").set_value("dışarı").run()
    at.radio(key="lz_t").set_value("artıyor").run()
    shown = {m.label: m.value for m in at.metric}
    assert shown["İndüksiyon akımı"] == "saat yönü"
    at.radio(key="lz_t").set_value("azalıyor").run()
    shown = {m.label: m.value for m in at.metric}
    assert shown["İndüksiyon akımı"] == "saat yönünün tersi"


def test_assessment_quiz_submit_and_export():
    at = run(page("14_"))
    key = "q_eval_Serbest kullanım_Tümü_Form A_q10-01"
    at.radio(key=key).set_value("4")
    submit = [b for b in at.button if "kontrol" in b.label.lower()][0]
    submit.click().run()  # form içindeki değerler gönderimle birlikte işlenir
    assert not at.exception
    ev = [e for e in at.session_state["events"] if e["tur"] == "test"]
    assert any(e["soru_id"] == "q10-01" and e["dogru"] is True for e in ev)


def test_scenario_correct_and_wrong_answers():
    at = run(page("02_"))
    at.number_input(key="scn_in_sc-sarj-kablosu_0").set_value(0.5)
    at.button(key="scn_btn_sc-sarj-kablosu_0").click().run()
    assert at.session_state["answered_scenarios"]["sc-sarj-kablosu_0"]["ok"] is False
    at.number_input(key="scn_in_sc-sarj-kablosu_0").set_value(0.713)
    at.button(key="scn_btn_sc-sarj-kablosu_0").click().run()
    state = at.session_state["answered_scenarios"]["sc-sarj-kablosu_0"]
    assert state == {"ok": True, "tries": 2}
    kinds = [e["tur"] for e in at.session_state["events"]]
    assert kinds.count("senaryo") == 2 and not at.exception


def test_scenario_check_without_input_is_ignored():
    at = run(page("02_"))
    at.button(key="scn_btn_sc-sarj-kablosu_0").click().run()
    assert not at.exception
    assert "sc-sarj-kablosu_0" not in at.session_state["answered_scenarios"]
    assert any("cevabını yaz" in i.value for i in at.info)


def test_scenario_tolerance_boundaries():
    from app.components.scenario_widget import is_correct
    assert is_correct(10.2, 10.0, 0.03) and not is_correct(10.4, 10.0, 0.03)
    assert is_correct(-9.8, -10.0, 0.03)


def test_page_quiz_can_load_other_questions():
    at = run(page("02_"))
    first_ids = {r.key for r in at.radio if r.key and r.key.startswith("q_akim_direnc_0_")}
    at.button(key="quiz_more_akim_direnc").click().run()
    assert at.session_state["quiz_round_akim_direnc"] == 1
    second_ids = {r.key for r in at.radio if r.key and r.key.startswith("q_akim_direnc_1_")}
    assert first_ids and second_ids and not at.exception
    assert {k.split("_")[-1] for k in first_ids}.isdisjoint({k.split("_")[-1] for k in second_ids})


def test_assessment_form_selection_changes_question_count():
    at = run(page("14_"))
    texts = lambda: [m.value for m in at.markdown]  # noqa: E731
    assert "36 soru" in texts()                         # Form A varsayılan
    at.selectbox(key="ev_form").set_value("Tüm soru havuzu").run()
    assert "108 soru" in texts()
    at.radio(key="ev_grade").set_value("10. sınıf").run()
    assert "27 soru" in texts()


def test_new_experiment_tabs_run_with_interaction():
    at = run(page("11_"))
    at.multiselect(key="ms_ions").set_value(["C-12", "C-13", "C-14"]).run()
    assert not at.exception
    at.multiselect(key="ms_ions").set_value([]).run()   # boş seçimde çökmemeli
    assert not at.exception
    at = run(page("13_"))
    at.select_slider(key="gr_v").set_value(380).run()
    assert not at.exception
    at = run(page("07_"))
    at.radio(key="pm_view").set_value("3B yüzey").run()
    assert not at.exception


@pytest.mark.parametrize("title, label", [
    ("Ohm yasası (V–I)", "ohm"), ("RC devresinde sığaç yükleme", "rc"),
    ("Solenoid: B–I (telefon manyetometresi)", "solenoid"), ("Telin pusula sapması", "pusula"),
    ("RL devresinde akım yükselişi (ileri düzey)", "rl"), ("Pusula iğnesinin sönümlü salınımı", "pusula_salinim")])
def test_validation_page_with_synthetic_example(title, label):
    at = run(page("15_"))
    at.selectbox(key="dv_exp").set_value(title).run()
    at.toggle(key=f"dv_ex_{label}").set_value(True).run()
    assert not at.exception
    assert any("SENTETİK" in w.value for w in at.warning)      # örnek veri her zaman işaretli
    mape = next(m for m in at.metric if m.label == "MAPE")
    assert float(mape.value.replace("%", "").strip().replace(",", ".")) < 5.0   # gürültülü ama tutarlı örnek
    assert any("Parametre uydurması" in m.value for m in at.markdown)


def test_validation_page_without_data_shows_prompt():
    at = run(page("15_"))
    assert not at.exception and any("CSV" in i.value for i in at.info)


A11Y_KEYS = ("a11y_colorblind", "a11y_reduce_motion", "a11y_describe")


@pytest.mark.parametrize("prefix, has_animation", [("03_", True), ("06_", True), ("07_", False), ("11_", True),
                                                   ("12_", True), ("13_", True), ("15_", False)])
def test_pages_run_with_all_accessibility_options(prefix, has_animation):
    at = run(page(prefix))
    for key in A11Y_KEYS:
        at.sidebar.toggle(key=key).set_value(True)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert any("Hareket azaltıldı" in c.value for c in at.caption) == has_animation   # animasyonlar durağanlaştı
    if prefix != "15_":                                                   # 15'te veri yüklenmeden grafik yok
        assert any("metin olarak oku" in e.label for e in at.expander)    # grafik açıklamaları


def test_accessibility_options_default_off():
    at = run(page("03_"))
    assert all(at.sidebar.toggle(key=k).value is False for k in A11Y_KEYS)
    assert not any("Hareket azaltıldı" in c.value for c in at.caption)


def test_live_current_view_and_comparison_in_ohm_page():
    at = run(page("03_"))
    at.radio(key="ohm_mode").set_value("Seri / paralel devre").run()
    at.radio(key="sp_view").set_value("Canlı akım").run()
    assert not at.exception
    at.radio(key="sp_kind").set_value("paralel").run()
    assert not at.exception and any("Noktaların hızı" in c.value for c in at.caption)
    at = run(page("03_"))
    assert any("yan yana karşılaştır" in e.label for e in at.expander)


def test_new_tabs_present_on_existing_pages():
    expected = {"06_": ["Alan akışı", "Sürükle-bırak"], "11_": ["Karşılaştır"], "12_": ["Mıknatısı sürükle", "Girdap", "Kablosuz", "Dönen"],
                "13_": ["Enerji nakli"]}
    for prefix, names in expected.items():
        at = run(page(prefix))
        labels = " | ".join(t.label for t in at.tabs)
        for name in names:
            assert name in labels, (prefix, name)
    # önceki sekmeler korunur
    assert "Coulomb kuvveti" in " | ".join(t.label for t in run(page("06_")).tabs)
    assert "Mıknatıs–halka" in " | ".join(t.label for t in run(page("12_")).tabs)


def test_lorentz_compare_tab_and_flow_tab_interactive():
    at = run(page("11_"))
    at.radio(key="lzc_who").set_value("Elektron (−)").run()
    assert not at.exception
    at = run(page("06_"))
    at.slider(key="efl_q1").set_value(0.0).run()
    at.slider(key="efl_q2").set_value(0.0).run()
    assert not at.exception and any("sıfırdan farklı" in i.value for i in at.info)


def test_grid_page_transformer_hint_matches_selected_voltage():
    at = run(page("13_"))
    assert any("transformatör gerekmez" in i.value for i in at.info)          # 10 kV: dönüşüm yok
    at.select_slider(key="gr_v").set_value(100).run()
    assert any("N_s/N_p = 10 olan" in i.value for i in at.info)


def test_sidebar_scenario_progress_updates_immediately():
    at = run(page("02_"))
    at.number_input(key="scn_in_sc-sarj-kablosu_0").set_value(0.713)
    at.button(key="scn_btn_sc-sarj-kablosu_0").click().run()
    assert any("Senaryo soruları: 1 / 1 doğru" in m.value for m in at.sidebar.markdown)
    at.number_input(key="scn_in_sc-sarj-kablosu_1").set_value(9.99)
    at.button(key="scn_btn_sc-sarj-kablosu_1").click().run()
    assert any("Senaryo soruları: 1 / 2 doğru" in m.value for m in at.sidebar.markdown)


NEW_TABS = {"03_": None, "04_": ["Sigorta atması"], "05_": ["Ek animasyonlar"], "08_": ["Ek animasyonlar"], "10_": ["Ek animasyonlar"],
            "11_": ["Siklotron"], "12_": ["Bobinli ampul", "Girdap diski"], "13_": ["LC salınımı"]}


def test_all_new_animation_tabs_exist_and_old_ones_are_kept():
    old_tabs = {"04_": "Prizde aşırı yük", "05_": "Çubuk mıknatıs", "08_": "Sığaç", "10_": "Paralel teller", "11_": "Kütle spektrometresi",
                "12_": "Girdap akımı freni", "13_": "Seri RLC ve rezonans"}
    for prefix, names in NEW_TABS.items():
        at = run(page(prefix))
        assert not at.exception, (prefix, [e.value for e in at.exception])
        labels = " | ".join(t.label for t in at.tabs)
        for name in names or []:
            assert name in labels, (prefix, name)
        if prefix in old_tabs:
            assert old_tabs[prefix] in labels


def test_ohm_page_has_battery_animation_mode_and_keeps_old_modes():
    at = run(page("03_"))
    at.radio(key="ohm_mode").set_value("🎬 Pil uç gerilimi (animasyon)").run()
    assert not at.exception and any("En büyük güç" in m.label for m in at.metric)
    at.radio(key="ohm_mode").set_value("Ohm Yasası (V–I)").run()
    assert not at.exception and any("R₁ için akım" in m.label for m in at.metric)


def test_new_animation_controls_are_interactive_without_errors():
    at = run(page("05_"))
    at.radio(key="m_anim").set_value("Demir tozu ile alan çizgileri").run()
    for kind in ("Zıt kutuplar karşı karşıya (çeker)", "Aynı kutuplar karşı karşıya (iter)", "Akım geçen düz tel"):
        at.radio(key="fil_kind").set_value(kind).run()
        assert not at.exception, kind
    at = run(page("08_"))
    at.radio(key="d_anim").set_value("Dielektrik levha kayması").run()
    at.radio(key="dil_bat").set_value("Çıkarılmış").run()
    assert not at.exception
    at.radio(key="d_anim").set_value("Osiloskop / katot ışınlı tüp").run()
    at.radio(key="crt_mode").set_value("Zaman tabanı").run()
    assert not at.exception
    at = run(page("10_"))
    at.radio(key="mk_anim").set_value("Hall etkisi").run()
    at.radio(key="hall_car").set_value("p tipi (boşluk)").run()
    assert not at.exception and any("boşluk" in i.value for i in at.info)
    at = run(page("13_"))
    at.slider(key="lcs_R").set_value(5.0).run()
    assert not at.exception


def test_fuse_page_reports_melt_time_consistent_with_physics():
    from physics.circuits import safety
    at = run(page("04_"))
    at.select_slider(key="fz2_rated").set_value(10).run()
    at.slider(key="fz2_i").set_value(20.0).run()
    at.slider(key="fz2_tau").set_value(2.0).run()
    shown = next(m.value for m in at.metric if m.label == "Atma süresi")
    assert float(shown.split()[0].replace(",", ".")) == pytest.approx(safety.fuse_melt_time(20.0, 10, 2.0), abs=0.006)
    at.slider(key="fz2_i").set_value(8.0).run()
    assert any(m.value.startswith("Atmaz") for m in at.metric)
