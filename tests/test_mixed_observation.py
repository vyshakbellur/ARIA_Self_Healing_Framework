from aria.investigation.mixed_observation import request_view, resource_view


def test_evaluator_fields_not_copied():
    row={'trace_id':'t','product':'p','at':'time','status':200,'body':{'price':100},
         'slot':'slot-b','expected':1,'root_cause':'oracle','price_pass':False,'cohort':'target'}
    assert request_view([row])==[{'trace_id':'t','product':'p','at':'time','status':200,'body':{'price':100}}]


def test_only_observed_resource_identifiers():
    group={'resource':{'attributes':[{'key':'host.name','value':{'stringValue':'abc'}},
                                    {'key':'evaluator.culprit','value':{'stringValue':'secret'}}]}}
    assert resource_view(group)=={'host.name':'abc'}
