import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.underlay_tunnel_with_ipsec_verify_pathchar_state
]
class UnderlayTunnelWithIpsecVerifyPathcharState(SystemVxoaPathCharTemp,TestCase):
    """
    VXOA-45867: Create a manual underlay tunnel with ipsec and verify pathchar-state for the tunnel
    author: wwei
    """
    def sp_tun_add_both(self,tunnel_name,sp1_bvi,sp2_bvi,arg1,arg2):
        self.spsessions[0].execute("interface tunnel %s create %s %s %s %s"%(tunnel_name,sp1_bvi,sp2_bvi,arg1,arg2))
        self.spsessions[1].execute("interface tunnel %s create %s %s %s %s"%(tunnel_name,sp2_bvi,sp1_bvi,arg1,arg2))
        self.spsessions[0].execute("interface tunnel %s admin up"%(tunnel_name))
        self.spsessions[1].execute("interface tunnel %s admin up"%(tunnel_name))
        self.spsessions[0].execute("interface tunnel %s ipsec enable"%(tunnel_name))
        self.spsessions[1].execute("interface tunnel %s ipsec enable"%(tunnel_name))
        time.sleep(15)


    def systemVxoaPathCharTemp(self):
        self.spa_bvi0 = self.tb_para['SP1_APPIP']
        self.spb_bvi0 = self.tb_para['SP2_APPIP']
        self.path_tx_state=self.drive_data['Path_State'][0]
        self.path_rx_state=self.drive_data['Path_State'][1]
        self.step.genStep("delete tunnels")
        deleteTunnel(self.spsessions)

        self.step.genStep("create underlay tunnel")
        self.sp_tun_add_both('t2',self.spa_bvi0,self.spb_bvi0,'10','1500')

        if compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361'))):
            self.ipsecVerifyPathcharStateFor_8_2_0_0()
        elif compareApplianceVersion(self.spsessions[0], "8.1.8"):
            self.ipsecVerifyPathcharState()
        else:
            pass




    def ipsecVerifyPathcharStateFor_8_2_0_0(self):
        self.step.genStep("check tunnel t2's state before sending flow")
        spa_output=self.spsessions[0].execute("show int tunnel t2 pathchar-state")

        self.step.genStep("check Pathchar state")
        a = ' '.join(spa_output.split())
        b = re.findall(r'Pathchar state:(.*) TX failed state', a)[0]
        assert_true('Active' in b)
        time.sleep(1)

        self.step.genStep("check TX failed state")
        b3 = re.findall(r'TX failed state:(.*) RX failed state', a)[0]
        assert_true('0' in b3)

        self.step.genStep("check RX failed state")
        b4 = re.findall(r'RX failed state:(.*) Last data sent', a)[0]
        assert_true('0' in b4)




    def ipsecVerifyPathcharState(self):
        self.step.genStep("check tunnel t2's state before sending flow")
        spa_output=self.spsessions[0].execute("show int tunnel t2 pathchar")

        self.step.genStep("check Path TX state")
        a = ' '.join(spa_output.split())
        b = re.findall(r'Path TX state:(.*) Path RX state', a)[0]
        assert_true('Long Idle' in b)

        self.step.genStep("check Path RX state")
        b2 = re.findall(r'Path RX state:(.*) TX failed state', a)[0]
        assert_true('Idle' in b2)

        self.step.genStep("check TX failed state")
        b3 = re.findall(r'TX failed state:(.*) RX failed state', a)[0]
        assert_true('0' in b3)

        self.step.genStep("check RX failed state")
        b4 = re.findall(r'RX failed state:(.*) Last data', a)[0]
        assert_true('0' in b4)

        self.step.genStep("check Idle indicator Tx cnt")
        b5 = re.findall(r'Idle Indicator TX cnt:(.*) Idle', a)[0]
        assert_true('0' in b5)



    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')

            self.step.genStep("Delete all route policies")
            deleteRoutePolicies(self.spsessions[0])
            deleteRoutePolicies(self.spsessions[1])
            self.step.genStep("Restore tunnels")
            resetTunnel(self.spsessions)

            rmWanemDelay(self.wanemsessions[0])
            rmWanemDelay(self.wanemsessions[1])
            closeWanemCliSession(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[1])
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def test_UnderlayTunnelWithIpsecVerifyPathcharState(self):
        self.systemVxoaPathCharTemp()

