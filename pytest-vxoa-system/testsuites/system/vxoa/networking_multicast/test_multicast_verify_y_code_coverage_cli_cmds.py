import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multicast,
    pytest.mark.networking_multicast,
    pytest.mark.test_multicast_verify_cli_cmds
]
class TestMulticastTestMulticastVerifyCliCmds(SystemVxoaMulticastTemp, TestCase):
    """
    VXOA-62134:
    Testplan/Testcase numbers: Code_Coverage.xlsx/word_testplan/6,7,8,9,10,11
    Verify multicast related cli commands to improve code coverage.
    author: Daneswari
    """
    def test_multicast_verify_code_coverage(self):
        res1 = self.spsessions[0].execute(("ip multicast route group " + lab_credentials.get('ip_3145') + " src-ip " + lab_credentials.get('ip_3146') + " iif lan0 oil wan0"))
        res2 = self.spsessions[0].execute(("no ip multicast group " + lab_credentials.get('ip_3145') + " src-ip " + lab_credentials.get('ip_3146')))
        #check status of interface igmp on non existing interface
        res3 = self.spsessions[0].execute("no igmp interface wan2")
        self.spsessions[0].execute("cli clear-history")
        self.spsessions[0].execute("cli session show-hidden")
        res4 = self.spsessions[0].execute("show files debug-dump sysdump-Setup3-ECV1-20211015-0353518.tgz")
        res5 = self.spsessions[0].execute("show application-builtin")
        res6 = self.spsessions[0].execute("term width -100")
        self.spsessions[0].execute("term width 204")
        self.spsessions[0].execute("term length 50")
        self.spsessions[0].execute("term type xterm-256color")
        self.spsessions[0].execute("show cli")
        self.spsessions[0].execute("show term")
        assert_true("add wan0" in res1, "Not able to add multicast route group")
        assert_true("deleting " in res2, "It should delete the added route group")
        assert_true("IGMP interface wan2 does not exist" in res3, "Error msg should display")
        assert_true("No such sysdump file" in res4, "Error msg should display")
        assert_true("Application  Ports" in res5, "it should display application ports")
        assert_true("Please enter a positive integer" in res6, "Error msg should display")
