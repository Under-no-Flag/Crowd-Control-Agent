import sys
from pathlib import Path

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from register_paper_b_external_verification import apply_signal, schedule
from score_paper_b_external_verification import summarize


PACKET = dict(booked=[2,2], total=12, issue=81, available_at=81)


def conditional():
    return dict(status="conditional",action=None,conditions=[
        dict(action="allocate_b", exact_confirmed_rates_per_s=[2,10], worlds=["private_label_never_read"])])


def execute(decision, reports):
    return apply_signal(decision,"F01",81,12,[2,2],reports)


@pytest.mark.parametrize("arm,reason,action",[
    ("timely","verified","allocate_b"),("late","late","baseline"),
    ("missing","missing","baseline"),("conflict","conflict","baseline")])
def test_registered_signal_delivery(arm,reason,action):
    reports = schedule("F01",PACKET)["assignments"]["low"]["arms"][arm]
    assert execute(conditional(),reports) == dict(action=action,reason=reason,triggered=arm=="timely")


def test_gate_reads_only_matching_publications_not_latent_labels():
    assignments = schedule("F01",PACKET)["assignments"]
    assert execute(conditional(),assignments["high"]["arms"]["timely"])["reason"] == "no_matching_clause"
    reports = assignments["low"]["arms"]["timely"]
    assert execute(conditional(), [reports[0],dict(reports[1],event="F02")])["reason"] == "missing"
    assert execute(conditional(), [reports[0],dict(reports[1],source="truth")])["reason"] == "missing"
    assert execute(conditional(), [reports[0],dict(reports[1],rate_per_s=9)])["reason"] == "conflict"
    assert execute(conditional(), [*reports,dict(reports[1],rate_per_s=8,available_at=82)])["triggered"]


def test_no_substitution_for_direct_and_abstention_and_tie():
    reports = schedule("F01",PACKET)["assignments"]["low"]["arms"]["timely"]
    assert execute(dict(action="baseline",status="direct",conditions=[]),reports)["reason"] == "direct"
    assert execute(dict(action=None,status="unresolved",conditions=[]),reports)["reason"] == "no_condition"
    decisions = conditional()
    decisions["conditions"].append(dict(decisions["conditions"][0],action="allocate_a"))
    assert execute(decisions,reports)["reason"] == "action_tie"


def test_undefined_error_and_fallback_rates_and_endpoint_denominators():
    c = dict(event="F01",conditional=True,triggered=False,reason="late",violation=True,
             harmful=True,service_harm=False,delta_J=0)
    t = dict(c,reason="verified",triggered=True,violation=False,harmful=False,delta_J=-750)
    summary = summarize([c,t])
    assert summary["trigger_rate_given_conditional"] == 0.5
    assert summary["conditional_default"]["violation_rate"] == 1
    assert summary["erroneous_rate_given_trigger"] == 0
    assert summary["all_tasks"]["mean_delta_J"] == -375
    none = summarize([dict(c,reason="direct",conditional=False)])
    assert none["trigger_rate_given_conditional"] is None
    assert none["erroneous_rate_given_trigger"] is None
    assert none["all_default"]["violation_rate"] is None
