import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import appliancehelper
import urllib.request, urllib.error, urllib.parse
import json
import copy
import time
import re
from api.common.globals import ApMgmGlobals
import logging
logger=logging.getLogger(__name__)

import ssl
ssl._create_default_https_context = ssl._create_unverified_context


pytestmark = [
    pytest.mark.systemtest_vxoa_test,
    pytest.mark.Overlay_Stickiness_Detailed,
    pytest.mark.test_verify_flow_is_enforced_on_the_same_overlay_from_spoke_B_with_LAN_side_VLAN_to_A_through_hub
]
class TestVerifyFlowIsEnforcedOnTheSameOverlayFromSpokeBWithLanSideVlanToAThroughHub(SystemVxoaVerifyFlowIsEnforcedTemp,TestCase):
    """
    testcase-5
    Verify that the flow is getting enforced  on the same overlay from the source spoke appliance B with LAN side VLAN to spoke appliance A through hub appliance
    eth1.16 on offshore6tgd1
    vlan <redacted-ip>/24 on lan0 of offshore6vxd.

    author:wwei

    """

    def test_TestVerifyFlowIsEnforcedOnTheSameOverlayFromSpokeBWithLanSideVlanToAThroughHub(self):
        self.step.genStep("configure a VLAN on the lan side of spoke2(offshore6vxd)")

        deployment_data={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"2000","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":False,"ecBoostBW":0,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1214')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"4","maxBW":{},"zone":0,"comment":""},{"ip":(lab_credentials.get('ip_1261')),"mask":"24","vlan":"16","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"lan1","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1216')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"5","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr3","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1204')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1202')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"1","maxBW":{"outbound":"2000"},"zone":0,"comment":""}]},{"devNum":"rtr4","ifName":"wan1","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1210')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1208')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"2","maxBW":{"outbound":"2000"},"zone":0,"comment":""}]}],"dpRoutes":[]}
        appliancePostBySp(tail_url="deployment",data=deployment_data,sp=self.sps[3])

        self.step.genStep("configure a route on offshore6vxa")
        routes_configured_data = {"prefix": {("0.0.0.0/0"): {"advert": True, "advert_bgp": False, "advert_ospf": False,
                                                           "nhop": {("0.0.0.0"): {"interface": {
                                                               "default": {"dir": "ANY", "metric": "30"}}}}}}}
        appliancePost("subnets3/configured", routes_configured_data)

        gmsrest = GmsRest()
        gmsrest.pushLabels()
        time.sleep(10)

        self.step.genStep("configure labels on deployment.")
        self.configLablesOnDeployment()
        self.configureLocallanLocalwan()


        self.step.genStep("Make sure enforce overlay is disabled on Hub.")
        self.spsessions[0].execute("system enforce-overlay disable")
        time.sleep(10)

        self.step.genStep("Have Overlay1 and Overlay2 created with Overlay1 has more priority")
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))

        self.step.genStep("configure offshore6-ecva as hub")
        postGmsRestSession(tail_url="appliance/networkRoleAndSite?nePk="+self.nepk['offshore6-ecva'], post_data={"id": self.nepk['offshore6-ecva'], "networkRole": 1})
        self.configureTwoOverlay()
        time.sleep(10)

        self.step.genStep("apply overlay Overlay_2 on vxa,vxb,vxd")
        #apply_overlay_data_2={"1":[self.nepk['offshore6-ecva'],self.nepk['offshore6-ecvb'],self.nepk['offshore6-ecvd']],"2":[self.nepk['offshore6-ecva'],self.nepk['offshore6-ecvb'],self.nepk['offshore6-ecvd']]}
        apply_overlay_data_2 = [
            {"nePk": self.nepk['offshore6-ecva'], "overlayId": "1"},
            {"nePk": self.nepk['offshore6-ecvb'], "overlayId": "1"},
            {"nePk": self.nepk['offshore6-ecvd'], "overlayId": "1"},
            {"nePk": self.nepk['offshore6-ecva'], "overlayId": "2"},
            {"nePk": self.nepk['offshore6-ecvb'], "overlayId": "2"},
            {"nePk": self.nepk['offshore6-ecvd'], "overlayId": "2"}
        ]
        postGmsRestSession(tail_url="gms/overlays/association", post_data=apply_overlay_data_2)

        self.step.genStep(" Create a route policy on hub with priority of 110 with matching criteario of source of spoke1 lan subnet and destinaiton of spoke2 lan subnet, with the set action of destnation of Overlay2's overlay tunnel")

        offshore6vxb_subnet = self.drive_data["offshore6-ecvb_subnet"][0]
        offshore6vxd_subnet = self.drive_data["offshore6-ecvd_subnet"][1]
        time.sleep(90)
        info = self.spsessions[0].execute("show tunnel brief")
        time.sleep(5)
        logger.info(info)
        offshore6_vxb_Overlay2 = re.findall(r'Tunnel to_offshore6-ecvb_Overlay2\((.*)\) state', info)[0]
        offshore6_vxd_Overlay2 = re.findall(r'Tunnel to_offshore6-ecvd_Overlay2\((.*)\) state', info)[0]

        data_110 = {"comment": "", "set": {
            "0": {"down_action": "pass-through", "auto_overlay": 0, "drop_ena": False, "auto_ena": False,
                  "passthru_ena": False, "passthru_shape_ena": True, "tun_pri": offshore6_vxd_Overlay2, "peer": "",
                  "auto_prefif": "none", "auto_mod": "default"}},
                    "match": {"0": {"src_ip": offshore6vxb_subnet, "dst_ip": offshore6vxd_subnet}}}
        data_120 = {"comment": "", "set": {
            "0": {"down_action": "pass-through", "auto_overlay": 0, "drop_ena": False, "auto_ena": False,
                  "passthru_ena": False, "passthru_shape_ena": True, "tun_pri": offshore6_vxb_Overlay2, "peer": "",
                  "auto_prefif": "none", "auto_mod": "default"}},
                    "match": {"0": {"src_ip": offshore6vxd_subnet, "dst_ip": offshore6vxb_subnet}}}
        data = {"data": {"map1": {"prio": {"110": data_110, "120": data_120}}}}
        appliancePost("routeMaps", data)
        time.sleep(20)
        self.step.genStep("start traffic from tgd1 to tgb1.")
        sendTrafficsOnPortsByTcpPerf(self.tgb1, self.tgd1, ports=['2481'])
        time.sleep(30)

        self.step.genStep("get flows")
        #flows = applianceGet("flows?filter=all&uptime=anytime&bytes=total")
        #flows=applianceGetBySp("flows?filter=all&uptime=anytime&&&&&&&&&&",self.sps[0])
        flows=applianceGet("flows?filter=all&uptime=anytime&bytes=total")
        rx_action_1 = ''
        lan_routing_1 = ''
        priority_in_map_1 = 0
        logger.info(flows)
        self.step.genStep("get flow details for id and seq")
        flowsdetails_1 = self.getAppointedflowDetail(flows, port=2481, id_i=0, seq_i=0)
        logger.info(flowsdetails_1)
        rx_action_1 = self.getParaValueInGeneralRoute(flowsdetails_1, para_key='Rx Action')
        lan_routing_1 = self.getParaValueInGeneralRoute(flowsdetails_1, para_key='LAN routing')
        priority_in_map_1 = self.getPriorityInMap(flowsdetails_1, para_key='Priority in Map')

        self.step.genStep("rx_action_1:%s" % (rx_action_1))
        assert_true('to_offshore6-ecvd_Overlay1' in rx_action_1)

        self.step.genStep("lan_routing_1:%s" % (lan_routing_1))
        assert_true('HAIRPIN1' in lan_routing_1)

        self.step.genStep("priority_in_map_1:%s" % (priority_in_map_1))
        assert_true(priority_in_map_1==20000)

        tx_action_2 = ''
        lan_routing_2 = ''
        priority_in_map_2 = 0

        self.step.genStep("get flow details for id and seq")
        flowsdetails_2 = self.getAppointedflowDetail(flows, port=2481, id_i=1, seq_i=1)

        tx_action_2 = self.getParaValueInGeneralRoute(flowsdetails_2, para_key='Tx Action')
        lan_routing_2 = self.getParaValueInGeneralRoute(flowsdetails_2, para_key='LAN routing')
        priority_in_map_2 = self.getPriorityInMap(flowsdetails_2, para_key='Priority in Map')

        self.step.genStep("tx_action_2:%s" % (tx_action_2))
        assert_true('to_offshore6-ecvb_Overlay1' in tx_action_2)

        self.step.genStep("lan_routing_2:%s" % (lan_routing_2))
        assert_true('HAIRPIN2' in lan_routing_2)

        self.step.genStep("priority_in_map_2:%s" % (priority_in_map_2))
        assert_true(priority_in_map_2 ==None)

        self.step.genStep("stop traffic.")
        abortSendTrafficsByTcpPerf(self.tgd1, self.tgb1)

        self.step.genStep("Make sure enforce overlay is enable on Hub.")
        self.spsessions[0].execute("system enforce-overlay enable")
        time.sleep(20)

        self.step.genStep("start traffic from tgb1 to tgd1 again.")
        sendTrafficsOnPortsByTcpPerf(self.tgb1, self.tgd1, ports=['2481'])
        time.sleep(30)

        self.step.genStep("get flows")
        #flows_2 = applianceGet("flows?filter=all&uptime=anytime&bytes=total")
        flows_2 = applianceGetBySp("flows?filter=all&uptime=anytime&&&&&&&&&&", self.sps[0])

        tx_action_3 = ''
        lan_routing_3 = ''
        priority_in_map_3 = ''

        self.step.genStep("get flow details for id and seq")
        flowsdetails_3 = self.getAppointedflowDetail(flows_2, port=2481, id_i=0, seq_i=0)

        tx_action_3 = self.getParaValueInGeneralRoute(flowsdetails_3, para_key='Tx Action')
        lan_routing_3 = self.getParaValueInGeneralRoute(flowsdetails_3, para_key='LAN routing')
        priority_in_map_3 = self.getPriorityInMap(flowsdetails_3, para_key='Priority in Map')

        self.step.genStep("tx_action_3:%s" % (tx_action_3))
        assert_true('to_offshore6-ecvd_Overlay1' in tx_action_3)

        self.step.genStep("lan_routing_3:%s" % (lan_routing_3))
        assert_true('HAIRPIN1' in lan_routing_3)

        self.step.genStep("priority_in_map_3:%s" % (priority_in_map_3))
        assert_true('Enforce Overlay' in priority_in_map_3)

        tx_action_4 = ''
        lan_routing_4 = ''
        priority_in_map_4 = 0

        self.step.genStep("get flow details for id and seq")
        flowsdetails_4 = self.getAppointedflowDetail(flows_2, port=2481, id_i=1, seq_i=1)

        tx_action_4 = self.getParaValueInGeneralRoute(flowsdetails_4, para_key='Tx Action')
        lan_routing_4 = self.getParaValueInGeneralRoute(flowsdetails_4, para_key='LAN routing')
        priority_in_map_4 = self.getPriorityInMap(flowsdetails_4, para_key='Priority in Map')

        self.step.genStep("tx_action_4:%s" % (tx_action_4))
        assert_true('to_offshore6-ecvb_Overlay1' in tx_action_4)

        self.step.genStep("lan_routing_4:%s" % (lan_routing_4))
        assert_true('HAIRPIN2' in lan_routing_4)

        self.step.genStep("priority_in_map_4:%s" % (priority_in_map_4))
        assert_true('Enforce Overlay' in priority_in_map_4)

        time.sleep(1)




    def tearDown(self):
        try:

            self.step.genStep("Delete a VLAN on the lan side of spoke2(offshore6vxd)")
            deployment_data={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"2000","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":False,"ecBoostBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1214')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"4","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"lan1","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1216')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"5","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr3","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1204')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1202')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"1","maxBW":{"outbound":"2000"},"zone":0,"comment":""}]},{"devNum":"rtr4","ifName":"wan1","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1210')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1208')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"2","maxBW":{"outbound":"2000"},"zone":0,"comment":""}]}]}
            appliancePostBySp("deployment", deployment_data, sp=self.sps[3])

            self.step.genStep("sotp sending traffic.")
            abortSendTrafficsByTcpPerf(self.tgd1,self.tgb1)

            self.step.genStep("Delete a route on offshore6vxa.")
            routes_configured_data={"prefix":{}}
            appliancePost("subnets3/configured", routes_configured_data)

            self.step.genStep("Delete Overlay.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()

            self.step.genStep("Delete route policies.")
            deleteRoutePolicies(self.spsessions[0])

            self.spsessions[0].execute("active-flows reset-all")
            time.sleep(10)

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)












