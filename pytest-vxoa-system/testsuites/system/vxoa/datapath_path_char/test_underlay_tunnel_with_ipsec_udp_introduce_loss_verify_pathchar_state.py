import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.underlay_tunnel_with_ipsec_udp_introduce_loss_verify_pathchar_state
]
class UnderlayTunnelWithIpsecUdpIntroduceLossVerifyPathcharState(SystemVxoaPathCharTemp,TestCase):
    """
    VXOA-45868: Create a manual underlay tunnel with ipsec-udp and introduce loss,verify pathchar-state for the tunnel
    author: wwei
    """
    def sp_tun_add_both(self,tunnel_name,sp1_bvi,sp2_bvi,arg1,arg2):
        self.spsessions[0].execute("interface tunnel %s create %s %s %s %s"%(tunnel_name,sp1_bvi,sp2_bvi,arg1,arg2))
        self.spsessions[0].execute("interface tunnel %s admin up"%(tunnel_name))
        self.spsessions[0].execute("interface tunnel %s ipsec enable"%(tunnel_name))
        self.spsessions[1].execute("interface tunnel %s create %s %s 100 auto udp"%(tunnel_name,sp2_bvi,sp1_bvi))
        self.spsessions[1].execute("interface tunnel %s admin up"%(tunnel_name))
        time.sleep(15)


    def systemVxoaPathCharTemp(self):
        self.spa_bvi0 = self.tb_para['SP1_APPIP']
        self.spb_bvi0 = self.tb_para['SP2_APPIP']
        self.delay_jitter_loss="0 0 10"
        self.step.genStep("delete tunnels")
        deleteTunnel(self.spsessions)

        self.step.genStep("create underlay tunnel")
        self.sp_tun_add_both('t2',self.spa_bvi0,self.spb_bvi0,'10','1500')

        self.step.genStep("Configure delay,jitter,loss to %s for eth1 on wanem1." % self.delay_jitter_loss)
        cfgWanCloudDelayJitterLoss(self.wanemsessions[0], self.delay_jitter_loss, "0 0 0")

        sp_version = getApplianceVersion(self.spsessions[0], "first_4d_int")
        if sp_version >= 8196:
            self.ipsecUdpIntroduceLossVerifyPathcharStateFor_8_2_0_0()
        elif sp_version>=8180 and sp_version<8196:
            self.ipsecUdpIntroduceLossVerifyPathcharState()
        else:
            pass

    def ipsecUdpIntroduceLossVerifyPathcharStateFor_8_2_0_0(self):
        self.step.genStep("check tunnel t2's state before sending flow")
        spa_output = self.spsessions[0].execute("show int tunnel t2 pathchar-state")

        self.step.genStep("check Pathchar state")
        a = ' '.join(spa_output.split())
        b = re.findall(r'Pathchar state:(.*) TX failed state', a)[0]
        assert_true('Down' in b)

        self.step.genStep("check TX failed state")
        b3 = re.findall(r'TX failed state:(.*) RX failed state', a)[0]
        assert_true('0' in b3)

        self.step.genStep("check RX failed state")
        b4 = re.findall(r'RX failed state:(.*) Last data sent', a)[0]
        assert_true('0' in b4)
        time.sleep(1)



    def ipsecUdpIntroduceLossVerifyPathcharState(self):
        self.step.genStep("check tunnel t2's state before sending flow")
        spa_output = self.spsessions[0].execute("show int tunnel t2 pathchar")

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


    def test_UnderlayTunnelWithIpsecUdpIntroduceLossVerifyPathcharState(self):
        self.systemVxoaPathCharTemp()

