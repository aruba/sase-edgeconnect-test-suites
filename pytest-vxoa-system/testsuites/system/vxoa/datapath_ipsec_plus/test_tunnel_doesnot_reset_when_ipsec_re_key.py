import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus,
    pytest.mark.datapath_ipsec_plus_common,
    pytest.mark.test_tunnel_doesnot_reset_when_ipsec_re_key,
    pytest.mark.skip()
]
class TestTunnelDoesnotResetWhenIpsecReKey(SystemVxoaIPsecPlusTemp, FlowsHelpers, TestCase):
    """
    VXOA-xxxx:Tunnel doesn't reset when IPSec Rekey
    To cover re-key in ipsec tunnel, choose one of case, zhigang
    support 8.2+
    author: Roxanne

    lifetime        - Absolute time after which an IPsec SA expires.
    lifebytes       - Number of bytes transmitted over an IPsec SA before it expires.
    So both lifetime and lifebyte trigger rekey and if you testing rekey, you should test both lifetime and lifebytes.
    When you are testing one, set the other one to a huge value so it does not interfere with your testing.

    if you want to test rekey based on lifebytes reliably
    1. set the lifetime to a huge number so this does not interfere with your testing
    2. set the lifebytes to say 10MB
    3. Send 11MB of data through the tunnel.
    4. Check SA creation time or “show tunnel tunnel_293 ipsec sas”

    If you want to test rekey based on lifetime reliably
    1. set the lifebytes to a huge number so this does not interfere with your testing
    2. set the lifetime to say 30 mins
    3. poll the SAs constantly for “time since esablished” on both appliances

    Once “time since esablished” hits its softlimit (lifetime - 10 mins), you will see new set of SAs
    You can confirm this by checking the counter
    show tunnel tunnel1 ipsec debug
    Rekey TO: 2
    """

    def init(self):
        self.case_num = 19
        self.rekey_log = "rekey.log"

    def updateIPSecAndIKEConfiguration(self):
        pass

    def test_tunnel_doesnot_reset_when_ipsec_re_key(self):
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        if not self.beyond8200:
            self.step.genInfo("Only support 8.2+")
        else:
            self.lifetime = "30"
            self.lifebytes = "4294967295"

            self.systemVxoaIPsecPlusTemp()
            self.step.genStep("wait 15 minutes and then start to log")
            time.sleep(900)
            self.writeRekeyLogOnClient(self.spsessions[0])
            self.writeRekeyLogOnClient(self.spsessions[1])
            self.step.genStep("wait 20 minutes and then start to save logs")
            time.sleep(1200)

            rekey_log0 = self.saveRekeyLogOnClient(self.spsessions[0])
            rekey_log1 = self.saveRekeyLogOnClient(self.spsessions[1])
            self.verifyRekey(rekey_log0, rekey_log1)
            self.verifyRekeyByDebug()
            self.verifyRekeyByCheckSA()
            self.verifyTunnelsUpCount(self.spsessions, max_tun=1)

    def writeRekeyLogOnClient(self, sess):
        self.step.genStep("Listen current log on client")
        applianceCliToShell(sess)
        sess.execute("nohup tail -f /var/log/messages|grep -i expired > %s &" % self.rekey_log)
        applianceShellToCli(sess)

    def saveRekeyLogOnClient(self, sess):
        applianceCliToShell(sess)
        sess.execute("killall -9 tail")
        log = sess.execute("cat %s" % self.rekey_log)
        self.step.genInfo(log)
        sess.execute("rm -f %s" % self.rekey_log)
        applianceShellToCli(sess)
        return log

    def verifyRekey(self, log1, log2):
        self.step.genStep("Check Rekey info in logs")
        log_detail = "closing expired CHILD_SA"
        assert_true((log_detail in log1) or (log_detail in log2))

    def verifyRekeyByDebug(self):
        self.step.genStep("Check Rekey TO value")
        response = self.spsessions[0].execute("show tunnel tunnel1 ipsec debug")
        rekey_to = re.findall(r'Rekey TO: (.*)', response)[0]
        self.step.genInfo("Expected Rekey TO >= 1, Actual Rekey TO: %s" % rekey_to)
        assert_true(int(rekey_to) >= 1)

    def verifyRekeyByCheckSA(self):
        self.step.genStep("Check SA creation time")
        response = self.spsessions[0].execute("show tunnel tunnel1 ipsec sas")
        self.step.genInfo(response)
        sa_times = re.findall(r'flag:0x1 creation\(hold\):(.\d+)', response)
        if len(sa_times) == 2:
            self.step.genInfo("Expected second SA in [600, 1200], Actual second SA: %s" % sa_times[1])
            assert_true(600 <= int(sa_times[1]) <= 1200)
        else:
            self.step.genInfo("Expected second SA in [600, 1200], Actual second SA: %s" % sa_times[0])
            assert_true(600 <= int(sa_times[0]) <= 1200)
