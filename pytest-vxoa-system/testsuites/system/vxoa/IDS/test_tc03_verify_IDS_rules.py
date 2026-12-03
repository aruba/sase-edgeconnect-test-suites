import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_IDS,
    pytest.mark.test_tc03_verify_IDS_rules,
    pytest.mark.IDS_sanity
]
class TestIDS3(SystemIDSTemp, TestCase):
    """
    Verify that IDS signatures are listed in orchestrator.
    author: srath
    """
    def test_tc03_verify_IDS_rules(self):
        rules = self.get_IDS_rules()
        assert len(rules) > 0, "No IDS rules found in orchestrator"

