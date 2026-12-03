import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common
]
class Test3rdPartyIpsecZscalerIkePublicipAuthSha1EncryAes128ModeMainIpsecAuthSha1EncryNullRotation(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-xxxx:Tunnel doesn't reset when IPSec Rekey
    To cover re-key in ipsec tunnel, choose one of case(VXOA-45192), zhigang
    Support 8.2+
    author: zdai
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[0] #<redacted-ip>
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0] #null
        self.ike_lifetime = 30
        self.ipsec_lifetime = 30
        self.ipsec_lifebytes = 4294967295
        self.rekey_log = "rekey.log"

    def test_3rdpartyipsec_zscaler_ike_publicip_auth_sha1_encry_aes128_mode_main_ipsec_auth_sha1_encry_null_rotation(self):
        self.systemVxoa3rdPartyIpsecTemp()

    def after(self):
        if self.beyond820:
            rekeyTO = self.getRekey()
            self.step.genStep("wait 15 minutes then start to log")
            time.sleep(900)  # 15min
            self.step.genStep("Start to log...")
            self.writeRekeyLogOnClient(self.spsessions[0])
            time.sleep(900)  # 15min
            rekey_log = self.saveRekeyLogOnClient(self.spsessions[0])
            CHILD_SA = self.verifyRekey(rekey_log)
            rekeyTO1 = self.getRekey()
            assert_true(CHILD_SA or (int(rekeyTO1) - int(rekeyTO) == 1))
            self.verifyTunnelUp()
        else:
            pass

    def writeRekeyLogOnClient(self, sess):
        self.step.genStep("Listen current log on client")
        applianceCliToShell(sess)
        sess.execute("nohup tail -f /var/log/messages|grep -i key > %s &" % self.rekey_log)
        applianceShellToCli(sess)

    def getRekey(self):
        self.step.genStep("Check Rekey TO value")
        response = self.spsessions[0].execute("show tunnel %s ipsec debug" % self.pt_tunnel[0])
        rekey_to = re.findall(r'Rekey TO: (\d)', response)[0]
        return rekey_to

    def saveRekeyLogOnClient(self, sess):
        applianceCliToShell(sess)
        sess.execute("killall -9 tail")
        sess.execute("pwd")
        log = sess.execute("cat %s" % self.rekey_log)
        self.step.genInfo(log)
        sess.execute("rm -f %s" % self.rekey_log)
        applianceShellToCli(sess)
        return log

    def verifyRekey(self, log):
        self.step.genStep("Check Rekey info in logs")
        return "detected rekeying of CHILD_SA child-a" in log
