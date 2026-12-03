import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.cfd_TE_852,
    pytest.mark.test_TE_852_to_not_generate_snapshots_tc01
]
class TestCFDTE852TC01(SystemVxoaTE852VXOA57508CFDTemp, TestCase):
    """
    VXOA-68929: CFD VXOA-57508/TE-852
                Verify snapshots are not generated for node.js crashes if configured as such.
    features:
    author: rbaranwal
    """

    def setUp(self):
        self.base_init()


    def test_TE_852_to_not_generate_snapshots_tc01(self):
        sp = self.sps[0]
        self.step.genStep("Disable snapshots generation for process node")
        cmd = "pm process node max-snapshots 0"
        self.spsession[sp['name']].execute(cmd)
        snapshot_count = self.get_proc_max_snapshots(sp, 'node')
        assert_true(snapshot_count == 0, "Expected max snapshot 0 in show output, "
                                         "but found max snapshot %s" % snapshot_count)
        spsession = self.spsession[sp['name']]
        snapshot_count_before = self.count_snapshot_files(spsession)
        proc_pid = self.get_proc_pid(sp, "/usr/bin/node /opt/tms/lib/web/content/node/app.js")
        applianceCliToShell(spsession)
        cmd = "kill -SIGQUIT %s" % proc_pid
        resp = spsession.execute(cmd)
        applianceShellToCli(spsession)
        self.step.genInfo("Wait 900 seconds for snapshot creation start")
        time.sleep(900)
        self.step.genStep("Checking staging directory, wait for snapshot being created")
        self.wait_till_staging_dir_is_empty(spsession)
        snapshot_count_after = self.count_snapshot_files(spsession)
        assert_true(snapshot_count_before == snapshot_count_after, "Unexpected Snapshot generated during test.")
        applianceCliToShell(spsession)
        expec_log_message = "snapshot will NOT be generated for node because of snapshot count set to 0"
        var_log_msgs = spsession.execute("grep \'%s\' /var/log/messages" % expec_log_message)
        applianceShellToCli(spsession)
        assert_true(var_log_msgs, "expected log message not found in /var/log/messages file")

    def tearDown(self):
        spsession = self.spsession[self.sps[0]['name']]
        self.step.genStep("Restore max-snapshots for process node to 4")
        cmd = "pm process node max-snapshots 4"
        self.spsession[self.sps[0]['name']].execute(cmd)
        self.step.genInfo("Wait 900 seconds for any leftover snapshot")
        time.sleep(900)
        applianceCliToShell(spsession)
        cmd = "rm -rf /var/opt/tms/snapshots/*node*"
        resp = spsession.execute(cmd)
        applianceShellToCli(spsession)