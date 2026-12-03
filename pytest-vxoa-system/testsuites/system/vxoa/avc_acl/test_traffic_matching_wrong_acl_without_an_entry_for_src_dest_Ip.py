import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_test,
    pytest.mark.avc_acl,
    pytest.mark.test_traffic_matching_wrong_acl_without_an_entry_for_src_dest_Ip
]
class TestTrafficMatchingWrongAclWithoutAnEntryForSrcDestIp(FlowsHelpers,TestCase):
    """

    author: wwei
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]
        self.tgb = self.tgs[1]
        self.tga_address = self.tgs[0]['mgmt_addr']
        self.tgb_address = self.tgs[1]['mgmt_addr']
        self.wanem = createWanemCliSession()
        self.spa_bvi0=self.tb_para['SP1_APPIP']
        self.spb_bvi0=self.tb_para['SP2_APPIP']
        self.sp1_cli_lan0=self.drive_data['sp1_cli_lan0'][0]
        self.auto5tga_eth1 = self.drive_data['auto5tga_eth1'][0]
        self.auto5tgb_eth1 = self.drive_data['auto5tgb_eth1'][0]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()


    def test_TrafficMatchingWrongAclWithoutAnEntryForSrcDestIp(self):

        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))

        self.step.genStep("configure acl named Test_ACL on both appliances,configure acl named AnyTraffic on both appliances.")
        acl_data={"data":{"Test_ACL":{"entry":{"10":{"src_ip":(lab_credentials.get('ip_1300') + "/24"),"comment":"","permit":True},"20":{"dst_ip":(lab_credentials.get('ip_1304') + "/24"),"comment":"","permit":True}}},"AnyTraffic":{"entry":{"3000":{"comment":"","permit":True}}}}}
        appliancePost("acls",acl_data)
        appliancePost("acls",acl_data,other_app='yes')

        self.step.genStep("configure overlay named Test_ACL and match traffic is Test_ACL")
        match_value_1={"acl":"Test_ACL"}
        self.add_Apply_Overlay(overlay_name="Test_ACL",match_value=match_value_1)

        self.step.genStep("configure overlay named DefaultOverlay and match traffic is AnyTraffic")
        match_value_2 = {"acl": "AnyTraffic"}
        self.add_Apply_Overlay(overlay_name="DefaultOverlay", match_value=match_value_2)


        self.step.genStep("start traffic from tga to tgb.")
        sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, ports=['2481'])
        time.sleep(60)

        self.step.genStep("get flows")
        flows_1 = applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        self.step.genStep("get flow details for id and seq")
        flowsdetails_1 = self.getAppointedflowDetail(flows_1, port=2481, id_i=0, seq_i=0)

        priority_in_map_1= self.getParaValueInGeneralRoute(flowsdetails_1, para_key='Priority in Map (ACL)')
        tx_action_1= self.getParaValueInGeneralRoute(flowsdetails_1, para_key='Tx Action')
        rx_action_1= self.getParaValueInGeneralRoute(flowsdetails_1, para_key='Rx Action')

        self.step.genStep("priority in map:%s"%(priority_in_map_1))
        self.step.genStep("tx_action_1:%s"%(tx_action_1))
        self.step.genStep("rx_action_1:%s"%(rx_action_1))

        assert_true("20000 (ACL: 10)" in priority_in_map_1)
        assert_true("to_AUTO5-VX1000B_Test_ACL" in tx_action_1)
        assert_true("to_AUTO5-VX1000B_Test_ACL" in rx_action_1)


        self.step.genStep("Modify the both the ACL rules of Test_ACL from permit to deny")
        acl_data2={"data":{"AnyTraffic":{"entry":{"3000":{"comment":"","permit":True}}},"Test_ACL":{"entry":{"10":{"src_ip":(lab_credentials.get('ip_1300') + "/24"),"comment":"","permit":False},"20":{"dst_ip":(lab_credentials.get('ip_1304') + "/24"),"comment":"","permit":False}}}}}
        appliancePost("acls", acl_data2)
        appliancePost("acls", acl_data2, other_app='yes')
        time.sleep(120)

        self.step.genStep("get flows")
        flows_2= applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        self.step.genStep("get flow details for id and seq")
        flowsdetails_2= self.getAppointedflowDetail(flows_2, port=2481, id_i=0, seq_i=0)

        priority_in_map_2= self.getParaValueInGeneralRoute(flowsdetails_2, para_key='Priority in Map (ACL)')
        tx_action_2 = self.getParaValueInGeneralRoute(flowsdetails_2, para_key='Tx Action')
        rx_action_2 = self.getParaValueInGeneralRoute(flowsdetails_2, para_key='Rx Action')

        self.step.genStep("priority in map:%s" % (priority_in_map_2))
        self.step.genStep("tx_action_2:%s" % (tx_action_2))
        self.step.genStep("rx_action_2:%s" % (rx_action_2))

        assert_true("20001 (ACL: 3000)" in priority_in_map_2)
        assert_true("to_AUTO5-VX1000B_DefaultOverlay" in tx_action_2)
        assert_true("to_AUTO5-VX1000B_DefaultOverlay" in rx_action_2)


        self.step.genStep("Modify the both the ACL rules of Test_ACL from deny to Permit")
        acl_data={"data":{"Test_ACL":{"entry":{"10":{"src_ip":(lab_credentials.get('ip_1300') + "/24"),"comment":"","permit":True},"20":{"dst_ip":(lab_credentials.get('ip_1304') + "/24"),"comment":"","permit":True}}},"AnyTraffic":{"entry":{"3000":{"comment":"","permit":True}}}}}
        appliancePost("acls", acl_data)
        appliancePost("acls", acl_data, other_app='yes')
        time.sleep(120)

        self.step.genStep("get flows")
        flows_3= applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        self.step.genStep("get flow details for id and seq")
        flowsdetails_3= self.getAppointedflowDetail(flows_3, port=2481, id_i=0, seq_i=0)

        priority_in_map_3= self.getParaValueInGeneralRoute(flowsdetails_3, para_key='Priority in Map (ACL)')
        tx_action_3= self.getParaValueInGeneralRoute(flowsdetails_3, para_key='Tx Action')
        rx_action_3= self.getParaValueInGeneralRoute(flowsdetails_3, para_key='Rx Action')

        self.step.genStep("priority in map:%s" % (priority_in_map_3))
        self.step.genStep("tx_action_3:%s" % (tx_action_3))
        self.step.genStep("rx_action_3:%s" % (rx_action_3))

        assert_true("20000 (ACL: 10)" in priority_in_map_3)
        assert_true("to_AUTO5-VX1000B_Test_ACL" in tx_action_3)
        assert_true("to_AUTO5-VX1000B_Test_ACL" in rx_action_3)


        time.sleep(1)


    def add_Apply_Overlay(self,overlay_name,match_value):
        self.ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' and apply it to appliances." % self.ol)
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": overlay_name,
                'boostTraffic': False,
                "overlayFallbackOption": 2,
                "bondingPolicy": 2,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [wan_labels[self.drive_data['wan_labels'][1]]]},
                "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                   "localBreakout": {"primary": [wan_labels[self.drive_data['wan_labels'][1]]],
                                                     "backup": [wan_labels[self.drive_data['wan_labels'][0]]]}},
                "match":match_value,
                "topology": {"topologyType":1,"hubs":[],"useRegions":False}
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        #self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=5, loops=40, interval=20, passthroughinclude=True)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)


    def getAppointedflowDetail(self,flows,port,id_i,seq_i):
        data = flows['flows']
        new_data = []
        for data_son in data:
            for data_son_son in data_son:
                if data_son_son == port:
                    new_data.append(data_son)

        id = new_data[id_i][0]
        seq = new_data[seq_i][1]
        flowsdetails_1 = applianceGet("flowDetails2/?id=%s&seq=%s" % (id, seq))
        return flowsdetails_1

    def getParaValueInGeneralRoute(self,flowsdetails,para_key):
        para_value = ""
        Simplify_data_1 = flowsdetails[0]
        for data_son in Simplify_data_1['General']['Route']:
            if para_key in data_son:
                para_value = data_son[para_key]
                return para_value


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            abortSendTrafficsByTcpPerf(self.tgb,self.tga)

            self.step.genStep("Delete Overlay.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
