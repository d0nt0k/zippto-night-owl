"""A cloud redeploy can leave both the old parser and simulator in memory."""

from streamlit.testing.v1 import AppTest

import model
from analysis import scenarios


def old_simulation(*args, **kwargs):
    return {"cm": 0, "threshold": 1}


def old_answer(data, selection, question):
    return "obsolete"


scenarios.simulate = old_simulation
model.ask = old_answer
model.NAMES.pop("GMV", None)
app = AppTest.from_file("../app.py").run()
assert not app.exception
assert any("Break-even uncertain" in row.value for row in app.markdown)
assert any("Gross GMV" in row.value for row in app.markdown)
app.text_input[0].set_value("Which city has the most repeat buyers?")
app.button[0].click().run()
assert not app.exception and "Bengaluru 2,655" in app.session_state["history"][0][1]
assert model.ask is not old_answer and scenarios.simulate is not old_simulation
print(
    "A warm worker recovered both updated modules, simulation status and the chart-enabled parser."
)
