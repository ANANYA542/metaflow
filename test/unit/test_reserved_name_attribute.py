import pytest

from metaflow import FlowSpec, Parameter, step
from metaflow.lint import LintWarn, linter


class AssignsName(FlowSpec):
    @step
    def start(self):
        self.name = "xgboost"
        self.next(self.end)

    @step
    def end(self):
        pass


class AssignsNameInBranch(FlowSpec):
    @step
    def start(self):
        for i in range(2):
            if i:
                _, self.name = 1, "xgboost"
        self.next(self.end)

    @step
    def end(self):
        pass


class AssignsNameInLastStep(FlowSpec):
    @step
    def start(self):
        self.next(self.end)

    @step
    def end(self):
        self.name = "xgboost"


class NameParameter(FlowSpec):
    name = Parameter("name", default="alice")

    @step
    def start(self):
        self.next(self.end)

    @step
    def end(self):
        pass


class NameClassAttribute(FlowSpec):
    name = "alice"

    @step
    def start(self):
        self.next(self.end)

    @step
    def end(self):
        pass


class InheritsNameParameter(NameParameter):
    pass


class AllowedUses(FlowSpec):
    # The attribute is `label`, so this does not clash with the flow name.
    label = Parameter("name", default="alice")

    @step
    def start(self):
        class Model(object):
            def __init__(self):
                self.name = "xgboost"

        model = Model()
        model.name = self.name
        self.model_name = model.name
        self.next(self.end)

    @step
    def end(self):
        pass


@pytest.mark.parametrize(
    "flow_cls, step_name",
    [
        (AssignsName, "start"),
        (AssignsNameInBranch, "start"),
        (AssignsNameInLastStep, "end"),
    ],
    ids=["assign", "nested_tuple_assign", "last_step"],
)
def test_assigning_name_in_step_is_rejected(flow_cls, step_name):
    with pytest.raises(LintWarn, match=r"\*%s\* assigns \*self\.name\*" % step_name):
        linter.run_checks(flow_cls._graph)


def test_error_points_to_the_assignment():
    with pytest.raises(LintWarn) as exc:
        linter.run_checks(AssignsName._graph)
    with open(__file__) as f:
        line = f.read().splitlines()[exc.value.line_no - 1]
    assert line.strip() == 'self.name = "xgboost"'


@pytest.mark.parametrize(
    "flow_cls",
    [NameParameter, NameClassAttribute, InheritsNameParameter],
    ids=["parameter", "class_attribute", "inherited_parameter"],
)
def test_class_level_name_is_rejected(flow_cls):
    with pytest.raises(LintWarn, match="class attribute \\*name\\*"):
        linter.run_checks(flow_cls._graph)


def test_other_uses_of_name_are_allowed():
    linter.run_checks(AllowedUses._graph)
