import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf,
    pytest.mark.test_tc40_cli_commands,
    pytest.mark.skip()
]
class TestTc40CliCommands(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-62139:
    Testplan/Testcase numbers: Code_Coverage.xlsx/word_testplan/2
    Testcase for verifying cli commands to improve code coverage.
    Kill tunneld process.
    Verify messages under /var/log/messages
    reboot. (To make sure tunneld precess restarts.)
    author: Daneswari
    """

    def init(self):
        pass
    def test_tc40_cli_commands(self):
        app_sess = ApplianceSession(self.sp1)
        applianceCliToShell(app_sess)
        self.step.genStep('Get PID for tunneld')
        tunneld_process = app_sess.execute("ps aux | grep tunneld")
        pid = re.search('admin\s+(\d+)\s+', tunneld_process).group(1)
        self.step.genStep('Kill tunneld process with PID')
        app_sess.execute("kill -USR1 "+ str(pid))
        self.step.genStep('Verfy text in var/log/messgaes')
        var_log_msg_SIGUSR = app_sess.execute('grep -r "Received SIGUSR1" /var/log/messages')
        var_log_msg_dump_start = app_sess.execute('grep -r "route table dump start" /var/log/messages')
        var_log_msg_dump_end = app_sess.execute('grep -r "route table dump end" /var/log/messages')
        assert_true(var_log_msg_SIGUSR)
        assert_true(var_log_msg_dump_start)
        assert_true(var_log_msg_dump_end)
        applianceShellToCli(app_sess)
        self.step.genStep('reboot appliance to restart tunneld process')
        app_sess.execute('reboot noconfirm')
        session.waitForAppliancesToReboot([app_sess])
        app_sess.close()
        time.sleep(50)
        app_sess = ApplianceSession(self.sp1)
        applianceCliToShell(app_sess)
        self.step.genStep('Get PID for tunneld after reboot')
        tunneld_process = app_sess.execute("ps aux | grep tunneld")
        pid_after_reboot = re.search('admin\s+(\d+)\s+', tunneld_process)
        assert_true(pid_after_reboot)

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