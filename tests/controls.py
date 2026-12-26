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
