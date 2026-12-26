from streamlit.testing.v1 import AppTest

from model import fmt, get, read

a = AppTest.from_file("../app.py").run()
assert not a.exception
s = ["Mumbai", "Day", "2", "control"]
for ctrl, val in zip(a.selectbox, s):
    ctrl.select(val)
a.run()
assert not a.exception
result = get(read(), s)
for metric in ["Orders", "GMV", "AOV", "Margin", "Repeat", "OnTime"]:
    assert any(fmt(metric, result[metric]) in entry.value for entry in a.markdown)
for opt in a.radio[0].options:
    a.radio[0].set_value(opt).run()
    assert not a.exception
a.text_input[0].set_value("Which city has the worst night margin?")
a.button[0].click().run()
assert not a.exception and a.session_state["history"]
print("Four controls, all drill-downs and question form passed.")
assert len(a.tabs) == 6
for k in (2, 3, 4):
    a.selectbox[6].select(k).run()
    assert not a.exception
    if k < 4:
        a.slider[0].set_value(75)
        a.slider[1].set_value(50).run()
        assert not a.exception
a.selectbox[4].select("Hyderabad")
a.selectbox[5].select("₹0 · Free")
a.selectbox[6].select(2).run()
assert not a.exception
print("All store counts, both retention controls and fee change passed.")
