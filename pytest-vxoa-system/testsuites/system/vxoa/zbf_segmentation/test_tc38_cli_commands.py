import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf,
    pytest.mark.test_tc38_cli_commands
]
class TestTc38CliCommands(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-62137:
    Testplan/Testcase numbers: Code_Coverage.xlsx/word_testplan/16,17,18,19,20,21,22,23
    Testcase for verifying cli commands related to segmentation and zones to improve code coverage.
    author: Daneswari
    """

    def init(self):
        self.new_seg = "new_seg"
        self.new_zone = "new_zone"
    def test_tc38_cli_commands(self):
        app_sess = ApplianceSession(self.sp1)
        self.step.genInfo("Display segments")
        segments = app_sess.execute("show segment names")
        new_seg_id = int(segments.split("\n")[-1].split()[0]) + 1
        self.step.genInfo("Add new segments")
        app_sess.execute("segment id "+ str(new_seg_id) + " " +self.new_seg)
        self.step.genInfo("Display segments")
        segments1 = app_sess.execute("show segment names")
        self.step.genInfo("Verify added segment")
        assert_true(self.new_seg in segments1, "new seg should be added")
        self.step.genInfo("Add dnat rule")
        app_sess.execute("segment dnat "+ str(new_seg_id) + (" 1 match matchstr dst_ip:" + lab_credentials.get('ip_1095') + "/32 set dst_vrf:0,trans_dst_ip:" + lab_credentials.get('ip_2422') + "/32"))
        self.step.genInfo("Display dnat rules")
        res = app_sess.execute("show segment dnat")
        self.step.genInfo("Display dnat rule in detail")
        res = app_sess.execute("show segment dnat "+ str(new_seg_id))
        self.step.genInfo("Verify added dnat rule")
        assert_true(("dst_vrf:0,trans_dst_ip:" + lab_credentials.get('ip_2422') + "/32")  in res, "Added dnat rule is not there")
        self.step.genInfo("Delete added dnat rule")
        res = app_sess.execute("no segment dnat " + str(new_seg_id))
        self.step.genInfo("Display dnat")
        res = app_sess.execute("show segment dnat " + str(new_seg_id))
        self.step.genInfo("Verify deleted dnat rule")
        assert_false(("dst_vrf:0,trans_dst_ip:" + lab_credentials.get('ip_2422') + "/32") in res, "deleted dnat rule shouldn't be present")
        self.step.genInfo("Add zone")
        self.add_zones([self.new_zone])
        self.step.genInfo("Display zones on default seg")
        res = app_sess.execute("show segment id 0 zones")
        self.step.genInfo("Verify added zone in list")
        assert_true(self.new_zone in res, "Added zone should be there")
        if res.split("\n")[-1].split()[2] == self.new_zone:
            new_idx = res.split("\n")[-1].split()[0]
        self.step.genInfo("Delete added zone")
        res = app_sess.execute("no segment id 0 zone idx " + new_idx)
        self.step.genInfo("Verfify zone is deleted or not")
        res = app_sess.execute("show segment id 0 zones")
        assert_false(self.new_zone in res, "deleted zone shouldn't display")
        self.step.genInfo("Delete added segment")
        app_sess.execute("no segment id " + str(new_seg_id))
        self.step.genInfo("Verfify added segment is deleted or not")
        segments1 = app_sess.execute("show segment names")
        assert_false(self.new_seg in segments1, "Deleted segment shouldn't be there")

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