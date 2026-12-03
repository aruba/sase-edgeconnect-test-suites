import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.underlay_tunnel_check_keep_alive_by_tunbug_verify_pathchar_state
]
class UnderlayTunnelCheckKeepAliveByTunbugVerifyPathcharState(SystemVxoaPathCharTemp,TestCase):
    """
    VXOA-45871: Create a manual underlay tunnel,check keep alive by tunbug and verify pathchar-state for the tunnel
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

    def abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall -9 iperf3")
        self.tgb['tgsess'].execute("killall -9 iperf3")


    def systemVxoaPathCharTemp(self):
        self.spa_bvi0 = self.tb_para['SP1_APPIP']
        self.spb_bvi0 = self.tb_para['SP2_APPIP']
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

        self.step.genStep("Check keepalives")
        spa_output=self.spsessions[0].execute("tunbug c2k")
        a = ' '.join(spa_output.split())
        b = re.findall(r't1 \| (.*) \|', a)[0]
        c = b.split()

        time.sleep(10)
        spa_output2=self.spsessions[0].execute("tunbug c2k")
        time.sleep(3)
        a2 = ' '.join(spa_output2.split())
        b2 = re.findall(r't1 \| (.*) \|', a2)[0]
        c2 = b2.split()
        assert_true(int(c2[0])>int(c[0]))
        assert_true(int(c2[1])>int(c[1]))
        assert_true(int(c2[3])>int(c[3]))
        assert_true(int(c2[4])>int(c[4]))

        if compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361'))):
            self.tunbugVerifyPathcharStateFor_8_2_0_0()
        elif compareApplianceVersion(self.spsessions[0],"8.1.8"):
            self.tunbugVerifyPathcharState()
        else:
            pass


    def tunbugVerifyPathcharStateFor_8_2_0_0(self):
        time.sleep(10)
        self.step.genStep("Check tunnel t1's pathchar before sending traffic from tga to tgb")
        spa_output3 = self.spsessions[0].execute("show int tunnel t1 pathchar-state")
        time.sleep(10)
        self.step.genStep("check Pathchar state")
        spa_output3_a = ' '.join(spa_output3.split())
        spa_output3_b = re.findall(r'Pathchar state:(.*) TX failed state', spa_output3_a)[0]
        assert_true('Active' in spa_output3_b)
        

        self.step.genStep("sending traffic from tga to tgb")
        self.sendIperfTraffic()

        self.step.genStep("Verify the flow go through tunnel")

        flowDetails=self.getFlowDetailRest(self.tb_para['TG1_DPIP'],self.tb_para['TG2_DPIP'],'2481',self.sps[0])

        self.step.genStep("Check tunnel t1's pathchar while sending traffic from tga to tgb")
        spa_output4 = self.spsessions[0].execute("show int tunnel t1 pathchar-state")

        self.step.genStep("check Pathchar state")
        spa_output4_a = ' '.join(spa_output4.split())
        spa_output4_b = re.findall(r'Pathchar state:(.*) TX failed state', spa_output4_a)[0]
        assert_true('Active' in spa_output4_b)
        time.sleep(3)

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



    def tunbugVerifyPathcharState(self):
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
        flowDetails=self.getFlowDetailRest(self.tb_para['TG1_DPIP'],self.tb_para['TG2_DPIP'],'2481',self.sps[0])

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


    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.step.genStep('stop sending traffic.')
            self.abortSendTrafficsByIperf()
            self.step.genStep("Delete all route policies")
            deleteRoutePolicies(self.spsessions[0])
            deleteRoutePolicies(self.spsessions[1])
            self.step.genStep("Restore tunnels")
            resetTunnel(self.spsessions)

            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


    def test_UnderlayTunnelCheckKeepAliveByTunbugVerifyPathcharState(self):
        self.systemVxoaPathCharTemp()








