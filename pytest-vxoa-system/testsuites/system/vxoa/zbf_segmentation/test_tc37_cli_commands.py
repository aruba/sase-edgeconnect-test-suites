import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf,
    pytest.mark.test_tc37_cli_commands
]
class TestTc37CliCommands(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-62136:To improve code coverage
    Testplan/Testcase numbers: Code_Coverage.xlsx/word_testplan/24,25,45,46,47
    Testcase for verifying cli commands show nat-map rule,  show disk information, show bypass information.
    author: Daneswari
    """

    def init(self):
        pass
    def test_tc37_cli_commands(self):
        app_sess = ApplianceSession(self.sp1)
        res1 = app_sess.execute("show nat-map map1")
        res2 = app_sess.execute("show nat-map")
        res3 = app_sess.execute("show system disk")
        res4 = app_sess.execute("show system disk brief")
        res5 = app_sess.execute("show system bypass mode")
        res6 = app_sess.execute("system bypass disable")
        res7 = app_sess.execute("show users")
        res8 = app_sess.execute("show whoami")
        assert_true("map1 configuration (ACTIVE)" in res1)
        assert_true("Total entries:" in res2 and "map1" in res2)
        assert_true("Disk ID" in res3)
        assert_true("Status" in res4)
        assert_true("Appliance Bypass Mode Configuration Setting: default" in res5)
        assert_true("Bypass is not supported on this platform." in res6)
        assert_true("Total users" in res7)
        assert_true("admin" in res8)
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