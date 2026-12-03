import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf,
    pytest.mark.test_tc39_cli_commands
]
class TestTc39CliCommands(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-62138:
    Testplan/Testcase numbers: Code_Coverage.xlsx/word_testplan/4,12,13,14
    Testcase for verifying cli commands to improve code coverage
    author: Daneswari
    """

    def init(self):
        pass
    def test_tc39_cli_commands(self):
        app_sess = ApplianceSession(self.sp1)
        applianceCliToShell(app_sess)
        res1 = app_sess.execute("getaddrinfo 4 www.google.com")
        res2 = app_sess.execute("getaddrinfo 6 www.google.com")
        res3 = app_sess.execute("getaddrinfo 8 www.google.com")
        applianceShellToCli(app_sess)
        res4 = app_sess.execute("show files snapshot")
        res5 = app_sess.execute("show files stats LAST_UPLOAD_TIMESTAMP1")
        res6 = app_sess.execute("show files stats LAST_UPLOAD_TIMESTAMP")
        assert_true(res1)
        assert_true(res2)
        assert_true("unknown" in res3)
        assert_true(res4)
        assert_true("No such file" in res5)
    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)