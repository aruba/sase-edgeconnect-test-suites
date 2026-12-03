import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.cfd_TE_852,
    pytest.mark.test_TE_852_generate_snapshots_tc02
]
class TestCFDTE852TC02(SystemVxoaTE852VXOA57508CFDTemp, TestCase):
    """
    VXOA-68930: CFD VXOA-57508/TE-852
                Verify snapshots are generated for node.js crashes if configured as such
                and to verify original snapshots are deleted and new created as per max-snapshots configured.
    features:
    author: rbaranwal
    """

    def setUp(self):
        self.base_init()


    def test_TE_852_generate_snapshots_tc02(self):
        sp = self.sps[0]
        spsession = self.spsession[sp['name']]
        applianceCliToShell(spsession)
        cmd = "rm -rf /var/opt/tms/snapshots/*node*"
        resp = spsession.execute(cmd)
        applianceShellToCli(spsession)
        self.step.genStep("Disable snapshots generation for process node")
        cmd = "pm process node max-snapshots 1"
        self.spsession[sp['name']].execute(cmd)
        snapshot_count = self.get_proc_max_snapshots(sp, 'node')
        applianceCliToShell(spsession)
        assert_true(snapshot_count == 1, "Expected max snapshot 1 in show output, "
                                         "but found max snapshot %s" % snapshot_count)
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
        files_after = self.list_snapshot_files(spsession, "node")
        assert_true(snapshot_count_after > snapshot_count_before,
                    "Node Snapshot Count is not generated as expected for first process restart")

        files_before = self.list_snapshot_files(spsession, "node")
        proc_pid = self.get_proc_pid(sp, "/usr/bin/node /opt/tms/lib/web/content/node/app.js")
        applianceCliToShell(spsession)
        cmd = "kill -SIGQUIT %s" % proc_pid
        resp = spsession.execute(cmd)
        applianceShellToCli(spsession)
        self.step.genInfo("Wait 900 seconds for snapshot creation start")
        time.sleep(900)
        self.step.genStep("Checking staging directory, wait for snapshot being created")
        self.wait_till_staging_dir_is_empty(spsession)
        snapshot_count_after_2 = self.count_snapshot_files(spsession)
        files_after = self.list_snapshot_files(spsession, "node")
        applianceCliToShell(spsession)
        cmd = "rm -rf /var/opt/tms/snapshots/*node*"
        resp = spsession.execute(cmd)
        applianceShellToCli(spsession)
        assert_true(snapshot_count_after_2 == 1)
        assert_true(files_before[0] not in files_after)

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
