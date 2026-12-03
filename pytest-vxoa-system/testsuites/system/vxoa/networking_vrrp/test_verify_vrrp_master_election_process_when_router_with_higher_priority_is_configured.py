import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp_vrf,
    pytest.mark.networking_vrrp,
    pytest.mark.Test_Verify_Vrrp_Master_Election_Process_When_Router_With_higher_Priority_Is_Configured
]
class test_Verify_Vrrp_Master_Election_Process_When_Router_With_higher_Priority_Is_Configured(SystemVxoaVRRPTemp_2,TestCase):
    """
    vrrp_06
    Verify the VRRP master election process when a new router with higher priority is configured
    author: wwei
    """


    def test_Verify_Vrrp_Master_Election_Process_When_Router_With_higher_Priority_Is_Configured(self):
        self.step.genStep("Configure VRRP on ECVB")
        self.config_vrrp('128', self.vrrp_ip, self.sps[1])

        time.sleep(60)

        self.step.genStep("Verify appliance(ecvb) becomes the master later")
        content_ecvb_2=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])[0]
        mode_ecvb_2=content_ecvb_2['mode']
        assert_equal(mode_ecvb_2,"master")

        tcpdump_ecvb=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        assert_true("VRRPv2" in tcpdump_ecvb)
        assert_true((lab_credentials.get('ip_1421')) in tcpdump_ecvb)
        assert_true("Advertisement" in tcpdump_ecvb)
        self.connectAppliance()
        time.sleep(5)

        self.step.genStep("create tunnel a_to_b on ecva")
        data_a_to_b={"tunnelUi_3":{"alias":"a_to_b","mode":"udp","source":self.ecva_wan0,"destination":self.ecvb_wan0,"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256}}
        appliancePostBySp("addMultipleTunnels",data_a_to_b,sp=self.sps[0])

        self.step.genStep("create tunnel b_to_a on ecvb")
        data_b_to_a={"tunnelUi_2":{"alias":"b_to_a","mode":"udp","source":self.ecvb_wan0,"destination":self.ecva_wan0,"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256}}
        appliancePostBySp("addMultipleTunnels",data_b_to_a,sp=self.sps[1])


        self.step.genStep("create tunnel a_to_c on ecva")
        data_a_to_c={"tunnelUi_4":{"alias":"a_to_c","mode":"udp","source":self.ecva_wan0,"destination":self.ecvc_wan0,"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256}}
        appliancePostBySp("addMultipleTunnels",data_a_to_c,sp=self.sps[0])

        self.step.genStep("create tunnel c_to_a on ecvc")
        data_c_to_a={"tunnelUi_2":{"alias":"c_to_a","mode":"udp","source":self.ecvc_wan0,"destination":self.ecva_wan0,"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256}}
        appliancePostBySp("addMultipleTunnels",data_c_to_a,sp=self.sps[2])
        time.sleep(120)

        self.step.genStep("From TGA to TGB (across the tunnel), ping the VRRP IP address")
        self.tga['tgsess'].execute("ping %s &"%(self.autovls_tgb_eth1))
        time.sleep(10)

        self.step.genStep("Get traffic and verify traffic")
        flows= applianceGet("flows?filter=all&uptime=anytime&bytes=total")
        target_flow= self.verifyInFlowsParameters(flows, arg1=self.autovls_tgb_eth1,arg2='Icmp')
        id=target_flow[0]
        seq=target_flow[1]
        target_flow_detail=applianceGet("flowDetails2/?id=%s&seq=%s"%(id,seq))
        #tx_action= self.getParaValueInGeneralRoute(target_flow_detail, para_key='Tx Action')
        rx_action= self.getParaValueInGeneralRoute(target_flow_detail, para_key='Rx Action')
        #assert_equal(rx_action,"a_to_b")   # RX action can't be always underlay tunnel, traffic can go through pass-through tunnel

        self.step.genStep("Configure VRRP on ECVC")
        self.config_vrrp('130', self.vrrp_ip, self.sps[2])

        time.sleep(60)

        self.step.genStep("The mode of vrrp on ecvc will become master with higher priority,the mode of vrrp on ecvb will become backup")
        content_ecvb_3=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])[0]
        content_ecvc_2=applianceGetBySp(RestURL.VRRP,sp=self.sps[2])[0]
        mode_ecvb_3=content_ecvb_3['mode']
        mode_ecvc_2=content_ecvc_2['mode']
        assert_equal(mode_ecvb_3,'backup')
        assert_equal(mode_ecvc_2,'master')

        self.tga['tgsess'].execute("killall -9 ping")
        time.sleep(60)

        self.step.genStep("Ping VRRP IP from TGA and TGB")
        self.tga['tgsess'].execute("ping %s &"%(self.autovls_tgb_eth1))
        time.sleep(30)

        self.step.genStep("Get traffic and verify traffic")
        flows_2= applianceGet("flows?filter=all&uptime=anytime&bytes=total")
        target_flow_2= self.verifyInFlowsParameters(flows_2, arg1=self.autovls_tgb_eth1,arg2='Icmp')
        id_2=target_flow_2[0]
        seq_2=target_flow_2[1]
        target_flow_detail_2=applianceGet("flowDetails2/?id=%s&seq=%s"%(id_2,seq_2))
        rx_action_2= self.getParaValueInGeneralRoute(target_flow_detail_2, para_key='Rx Action')
        assert_equal(rx_action_2,"a_to_c")
        time.sleep(1)


    def tearDown(self):
        try:
            self.tga['tgsess'].execute("killall -9 ping")

            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[1])
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[2])

            self.step.genStep("delete tunnels")
            deleteTunnel(self.spsessions)

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


