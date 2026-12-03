import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_tc7_Verification_tunnel_settings
]
class TestVerifyTunnelSettings(GmsAzureTemp,FlowsHelpers,unittest.TestCase):

    """
    VXOA-56471: Change vwan tunnel settings with different supported combination in orchestrator and verify Tunnels are re-established
    author: srajappa
    """
    def test_VerifyTunnelSettings(self):
        """ Default Settings {
          "admin": "up",
          "mode": "ipsec_ip",
          "autoMaxBandwidthEnabled": true,
          "presharedKey": "",
          "ikeAuthenticationAlgorithm": "sha1",
          "ikeEncryptionAlgorithm": "aes256",
          "dhgroup": "2",
          "ikeLifetime": 480,
          "dpdDelay": 10,
          "dpdRetry": 3,
          "idType": "address",
          "idStr": "",
          "exchangeMode": "aggressive",
          "ikeVersion": 2,
          "authenticationAlgorithm": "sha1",
          "encryptionAlgorithm": "aes256",
          "ipsecAntiReplayWindow": "1024",
          "lifebytes": 102400,
          "lifetime": 60,
          "pfs": false,
          "pfsgroup": "14"
        }

        """
        #change IKE settings and IPSEC settings AES_256, SHA_256, DH_GROUP_2
        key_phase1=[["aes256", "sha1", "2",False,"14"],["aes128", "sha1", "2",False,"14"],["aes128", "sha1","2", True,"1"],["aes256", "sha256","2",True,"2"],["aes256", "sha256","2",True,"14"]] # options not available in ui, to be tested once available ["aesauto", "sha1", "2",False,"14"],["aesauto", "sha256", "2",False,"14"]
        self.step.genStep('Get default tunnel settings.')
        self.default_settings = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_TUNNEL_SETTING)
        #logger.info(self.default_settings)
        self.new_settings=self.default_settings
        self.vmip = self.getAzureVmInterfaceIp()
        self.step.genStep('change tunnel settings.')
        for i in key_phase1:
            self.new_settings["ikeEncryptionAlgorithm"]=i[0]
            self.new_settings["ikeAuthenticationAlgorithm"]=i[1]
            self.new_settings["dhgroup"] = i[2]
            self.new_settings["authenticationAlgorithm"] = i[1]
            self.new_settings["encryptionAlgorithm"] = i[0]
            self.new_settings["pfs"] = i[3]
            self.new_settings["pfsgroup"] = i[4]
            self.step.genStep('post new tunnel settings of'+'phase1:-'+i[0]+" "+i[1])
            #logger.info(self.new_settings)
            postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_TUNNEL_SETTING, self.new_settings)
            time.sleep(180)
            self.result = self.VerifyPing(self.tgs2[0]['tgsess'], self.vmip)
            self.assertTrue(self.result)
            self.tunnel_setting=self.GetThirPartyPassthroughTunnel(self.netpk1)
            #logger.info(self.tunnel_setting)
            for k,v in list(self.tunnel_setting.items()):
                if "ThirdParty_Azure" in k:
                    self.assertEqual(v["ike_ealg"],i[0])
                    self.assertEqual(v["ike_aalg"], i[1])
                    self.assertEqual(v["dhgroup"], i[2])
                    self.assertEqual(v["operStatus"], "Up - Active")
                else:
                    continue
        self.step.genStep('post default tunnel settings back to original state')
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_TUNNEL_SETTING, self.default_settings)


