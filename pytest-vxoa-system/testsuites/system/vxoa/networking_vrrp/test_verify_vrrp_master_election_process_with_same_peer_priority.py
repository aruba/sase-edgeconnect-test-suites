import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp,
    pytest.mark.Test_Verify_Vrrp_Master_Election_Process_With_Same_Peer_Priority
]
class Test_Verify_Vrrp_Master_Election_Process_With_Same_Peer_Priority(SystemVxoaVRRPTemp_2,TestCase):
    """
    vrrp_05
    Verify the VRRP master election process with same Peer priority and advertisement interval
    author: wwei
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        '''drivedata path for temp'''
        #self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        #self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        #self.spsessions = map(lambda x: ApplianceSession(x), self.sps)
        self.sps_name=['autovls-ecva','autovls-ecvb', 'autovls-ecvc']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.gmsrest = GmsRest()

        # self.gmsrest.renameInterfaceLabels()
        self.tgs = createSpecificTgInfos(tgs_name=['tga', 'tgb'], params_match_rule='full')
        self.tga = self.tgs[0]
        self.tgb = self.tgs[1]
        self.tb = GmsTestGlobals.getTestbed().name
        time.sleep(1)
        self.vrrp_ip = self.drive_data['vrrp_ip'][0]

    def connectAppliance(self):
        self.sps_name = ['autovls-ecva', 'autovls-ecvb', 'autovls-ecvc']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]


    def verifyInFlowsParameters(self,flows_data,arg1,arg2):
        '''
        check arg1 and arg2 in flows(parameters)
        '''
        counter = 0
        target_data = []
        for col_data in flows_data["flows"]:
            marker_1 = 0
            marker_2 = 0
            for list_col_data in col_data:
                if arg1 in str(list_col_data):
                    marker_1 = 1
                if arg2 in str(list_col_data):
                    marker_2 = 1
                if marker_1 == 1 and marker_2 == 1:
                    target_data = flows_data["flows"][counter]
                    break
            counter = counter + 1
        assert_true(target_data)
        self.step.genStep("then the flows %s" % (target_data))
        return target_data


    def getParaValueInGeneralRoute(self,flowsdetails,para_key):
        para_value = ""
        Simplify_data_1 = flowsdetails[0]
        for data_son in Simplify_data_1['General']['Route']:
            if para_key in data_son:
                para_value = data_son[para_key]
                return para_value


    def test_Verify_Vrrp_Master_Election_Process_With_Same_Peer_Priority(self):

        self.step.genStep("On both appliances, enable subnet sharing and add local subnets.")
        for spsession in self.spsessions:
            configSubnetsSharing(spsession)
            configLocalSubnetsSharing(spsession)

        self.step.genStep("Configure vrrp on ecvb")
        ecva_wan0=self.drive_data['ecva_wan0'][0]
        ecvb_wan0=self.drive_data['ecvb_wan0'][0]
        ecvc_wan0=self.drive_data['ecvc_wan0'][0]
        autovls_tgb_eth1=self.drive_data['autovls_tgb_eth1'][0]


        self.config_vrrp('130', self.vrrp_ip, self.sps[1])

        self.config_vrrp('130', self.vrrp_ip, self.sps[2])

        time.sleep(60)

        self.step.genStep("Verify that with equal Priority the first configured appliance(ecvb) becomes the master")
        content_ecvb_2=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])[0]
        assert_equal(content_ecvb_2['mode'],"master")

        tcpdump_ecvb=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        assert_true("VRRPv2" in tcpdump_ecvb)
        assert_true((lab_credentials.get('ip_1421')) in tcpdump_ecvb)
        assert_true("Advertisement" in tcpdump_ecvb)

        self.connectAppliance()
        #applianceCliToShell(self.spsessions[1])
        #self.spsessions[1].execute("killall -9 tcpdump")
        #applianceShellToCli(self.spsessions[1])

        subshare_disable = ['system auto-subnet add-local-lan disable', 'system auto-subnet add-local-wan disable',
                            'system auto-subnet segment 0 add-local-lan disable',
                            'system auto-subnet segment 0 add-local-wan disable']
        for cmd in subshare_disable:
            self.spsessions[2].execute(cmd)

        time.sleep(5)

        self.step.genStep("create tunnel a_to_b on ecva")
        data_a_to_b={"tunnelUi_3":{"alias":"a_to_b","mode":"udp","source":ecva_wan0,"destination":ecvb_wan0,"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256}}
        appliancePostBySp("addMultipleTunnels",data_a_to_b,sp=self.sps[0])

        self.step.genStep("create tunnel b_to_a on ecvb")
        data_b_to_a={"tunnelUi_2":{"alias":"b_to_a","mode":"udp","source":ecvb_wan0,"destination":ecva_wan0,"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256}}
        appliancePostBySp("addMultipleTunnels",data_b_to_a,sp=self.sps[1])


        self.step.genStep("create tunnel a_to_c on ecva")
        data_a_to_c={"tunnelUi_4":{"alias":"a_to_c","mode":"udp","source":ecva_wan0,"destination":ecvc_wan0,"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256}}
        appliancePostBySp("addMultipleTunnels",data_a_to_c,sp=self.sps[0])

        self.step.genStep("create tunnel c_to_a on ecvc")
        data_c_to_a={"tunnelUi_2":{"alias":"c_to_a","mode":"udp","source":ecvc_wan0,"destination":ecva_wan0,"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256}}
        appliancePostBySp("addMultipleTunnels",data_c_to_a,sp=self.sps[2])
        time.sleep(5)

        self.tga['tgsess'].execute("pkill ping")
        time.sleep(10)
        self.tga['tgsess'].execute("ping %s &"%(autovls_tgb_eth1))
        time.sleep(20)

        self.step.genStep("Get traffic and verify traffic")
        flows= applianceGet("flows?filter=all&uptime=anytime&bytes=total")
        target_flow= self.verifyInFlowsParameters(flows, arg1=autovls_tgb_eth1,arg2='Icmp')
        id=target_flow[0]
        seq=target_flow[1]
        target_flow_detail=applianceGet("flowDetails2/?id=%s&seq=%s"%(id,seq))
        rx_action= self.getParaValueInGeneralRoute(target_flow_detail, para_key='Rx Action')
        assert_equal(rx_action,"a_to_b")


        time.sleep(1)


    def tearDown(self):
        try:
            self.tga['tgsess'].execute("pkill ping")

            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[1])
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[2])

            self.step.genStep("delete tunnels")
            deleteTunnel(self.spsessions)

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


