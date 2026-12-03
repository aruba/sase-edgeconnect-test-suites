import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.underlay_tunnel_bring_down_nexthop_check_keep_alive_by_tunbug_verify_pathchar_state,
    pytest.mark.skip()
]
class UnderlayTunnelBringDownNexthopCheckKeepAliveByTunbugVerifyPathcharState(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45872: Create a manual underlay tunnel,bring down nexthop and check keep alive by tunbug and verify pathchar-state for the tunnel
    author: shchen
    """

    def sp_tun_add_both(self,tunnel_name,sp1_bvi,sp2_bvi,arg1,arg2):
        self.spsessions[0].execute("interface tunnel %s create %s %s %s %s"%(tunnel_name,sp1_bvi,sp2_bvi,arg1,arg2))
        self.spsessions[1].execute("interface tunnel %s create %s %s %s %s"%(tunnel_name,sp2_bvi,sp1_bvi,arg1,arg2))
        self.spsessions[0].execute("interface tunnel %s admin up"%(tunnel_name))
        self.spsessions[1].execute("interface tunnel %s admin up"%(tunnel_name))
        self.spsessions[0].execute("interface tunnel %s ipsec enable"%(tunnel_name))
        self.spsessions[1].execute("interface tunnel %s ipsec enable"%(tunnel_name))
        time.sleep(15)

    def abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall -9 iperf3")
        self.tgb['tgsess'].execute("killall -9 iperf3")


    def systemVxoaPathCharTemp(self):
        self.spa_bvi0 = self.tb_para['SP1_APPIP']
        self.spb_bvi0 = self.tb_para['SP2_APPIP']
        self.delay_jitter_loss = "0 0 100"
        self.delay_jitter_loss_2 = "0 0 100"
        self.path_tx_state=self.drive_data['Path_State'][0]
        self.path_rx_state=self.drive_data['Path_State'][1]
        self.step.genStep("delete tunnels")
        deleteTunnel(self.spsessions)

        self.step.genStep("create underlay tunnel")
        self.sp_tun_add_both('t1',self.spa_bvi0,self.spb_bvi0,'10','1500')

        self.step.genStep("Add route policy")
        self.spsessions[0].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[0].execute("route-map map1 10 set auto-optimize if-down pass-through")
        self.spsessions[1].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[1].execute("route-map map1 10 set auto-optimize if-down pass-through")

        self.step.genStep("Bring down nexthop")
        self.configureDelayJitterLossOnWanem()

        self.step.genStep("Check keepalives")
        spa_output=self.spsessions[0].execute("tunbug c2k")
        a = ' '.join(spa_output.split())
        b = re.findall(r't1 \| (.*) \|', a)[0]
        c = b.split()

        time.sleep(3)
        spa_output2=self.spsessions[0].execute("tunbug c2k")
        a2 = ' '.join(spa_output2.split())
        b2 = re.findall(r't1 \| (.*) \|', a2)[0]
        c2 = b2.split()
        assert_true(int(c2[0])>int(c[0]))
        assert_true(int(c2[1])>int(c[1]))
        assert_true(int(c2[3])>int(c[3]))
        assert_true(int(c2[4])>int(c[4]))

        self.step.genStep("Check tunnel t1's pathchar before sending traffic from tga to tgb")
        spa_output3 = self.spsessions[0].execute("show int tunnel t1 pathchar")

        self.step.genStep("check Path TX state")
        spa_output3_a = ' '.join(spa_output3.split())
        spa_output3_b = re.findall(r'Path TX state:(.*) Path RX state', spa_output3_a)[0]
        assert_true('Long Idle' in spa_output3_b)

        self.step.genStep("check Path RX state")
        spa_output3_b2 = re.findall(r'Path RX state:(.*) TX failed state', spa_output3_a)[0]
        assert_true('Idle' in spa_output3_b2)

        self.step.genStep("sending traffic from tga to tgb")
        self.sendIperfTraffic()

        self.step.genStep("Verify the flow go through tunnel")
        flowDetails = self.getFlowDetailRest(self.tb_para['TG2_DPIP'],self.tb_para['TG2_DPIP'],'2481',self.sps[0])

        self.step.genStep("Check tunnel t1's pathchar while sending traffic from tga to tgb")
        spa_output4 = self.spsessions[0].execute("show int tunnel t1 pathchar")

        self.step.genStep("check Path TX state")
        spa_output4_a = ' '.join(spa_output4.split())
        spa_output4_b = re.findall(r'Path TX state:(.*) Path RX state', spa_output4_a)[0]
        assert_true('Send' in spa_output4_b)

        self.step.genStep("check Path RX state")
        spa_output4_b2 = re.findall(r'Path RX state:(.*) TX failed state', spa_output4_a)[0]
        assert_true('Receive' in spa_output4_b2)

        self.step.genStep("Check keepalives while sending traffic from tga to tgb")
        spa_output5=self.spsessions[0].execute("tunbug c2k")
        a5 = ' '.join(spa_output5.split())
        b5 = re.findall(r't1 \| (.*) \|', a5)[0]
        c5 = b5.split()
        time.sleep(3)

        spa_output6=self.spsessions[0].execute("tunbug c2k")
        a6 = ' '.join(spa_output6.split())
        b6 = re.findall(r't1 \| (.*) \|', a6)[0]
        c6 = b6.split()
        assert_true(int(c6[0]) > int(c5[0]))
        assert_true(int(c6[1]) > int(c5[1]))
        assert_true(int(c6[3]) > int(c5[3]))
        assert_true(int(c6[4]) > int(c5[4]))

        self.step.genStep("stop traffic from tga to tgb")
        self.abortSendTrafficsByIperf()
        time.sleep(1)


    def test_UnderlayTunnelBringDownNexthopCheckKeepAliveByTunbugVerifyPathcharState(self):
        self.systemVxoaPathCharTemp()
        self.step.genStep("Delete all route policies")
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        self.step.genStep("Restore tunnels")
        resetTunnel(self.spsessions)

    def configureDelayJitterLossOnWanem(self):
        self.step.genStep("Configure delay,jitter,loss to %s on wanem1." % self.delay_jitter_loss)
        cfgWanCloudDelayJitterLoss(self.wanemsessions[0], self.delay_jitter_loss, "0 0 0")
        cfgWanCloudDelayJitterLoss(self.wanemsessions[1], self.delay_jitter_loss_2, "0 0 0")
