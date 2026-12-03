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
    pytest.mark.test_initiate_icmp_tcp_udp_from_source_tg_on_spoke2_to_tg_on_hub
]
class TestInitiateIcmpTcpUdpFromSourceTgOnSpoke2ToTgOnHub(SystemVxoaVerifyFlowIsEnforcedTemp,TestCase):
    """
    testcase-22
    Initiate a ICMP, TCP and UDP  from source tg on source spoke to a tg on hub. Verify Flows Allowed
    author:wwei
    """


    def test_TestInitiateIcmpTcpUdpFromSourceTgOnSpoke2ToTgOnHub(self):

        pingAbort(src_tg=self.tgd1)
        abortSendTrafficsByTcpPerf(self.tga1, self.tgd1)
        abortSendTrafficsByIperf(server_tg_infos=self.tga1, client_tg_infos=self.tgd1)


        self.step.genStep("configure a route on offshore6vxa")
        routes_configured_data = {"prefix": {"0.0.0.0/0": {"advert": True, "advert_bgp": False, "advert_ospf": False,
                                                           "nhop": {"0.0.0.0": {"interface": {
                                                               "default": {"dir": "ANY", "metric": "30"}}}}}}}
        appliancePost("subnets3/configured", routes_configured_data)
        self.configureRoutes()

        gmsrest = GmsRest()
        gmsrest.pushLabels()
        time.sleep(10)

        self.step.genStep("configure labels on deployment.")
        self.configLablesOnDeployment()

        self.step.genStep("configure offshore6-ecva as hub")
        postGmsRestSession(tail_url="appliance/networkRoleAndSite?nePk="+self.nepk['offshore6-ecva'], post_data={"id": self.nepk['offshore6-ecva'], "networkRole": 1})
        time.sleep(10)

        self.step.genStep("configure overlay named test_overlay_1")
        data_1={"name":"test_overlay_1","topology":{"topologyType":1},"match":{"acl":""},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":[],"backup":[],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","boostTraffic":False,"overlayFallbackOption":3,"internetPolicy":{"policyList":["backhaul_via_overlay"]},"lanDscp":"trust-lan","wanDscp":"be","zoneId":0}
        postGmsRestSession(tail_url="gms/overlays/config", post_data=data_1)
        time.sleep(10)


        test_overlay_1_data={"1":{"0":{"name":"test_overlay_1","id":1,"topology":{"topologyType":2,"hubs":[],"useRegions":False,"externalHubs":[]},"match":{"overlayAcl":"{\"data\":{\"Overlay_test_overlay_1\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":["1"],"backup":["2"],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","tunnelUsagePolicy":{},"boostTraffic":False,"overlayFallbackOption":"3","lanDscp":"trust-lan","wanDscp":"be","internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":{"primary":[],"backup":[]}},"zoneId":0}}}
        putGmsRestSession(tail_url="gms/overlays/config/regions", put_data=test_overlay_1_data)
        time.sleep(10)

        self.step.genStep("apply overlay test_overlay_1 on vxa")
        #apply_test_overlay_1_data={"1":["0.NE","1.NE","3.NE"]}
        # apply_test_overlay_1_data = {"1": [self.nepk['offshore6-ecva'], self.nepk['offshore6-ecvb'], self.nepk['offshore6-ecvd']]}
        apply_test_overlay_1_data = [
                                    {"nePk": self.nepk['offshore6-ecva'], "overlayId": "1"},
                                    {"nePk": self.nepk['offshore6-ecvb'], "overlayId": "1"},
                                    {"nePk": self.nepk['offshore6-ecvd'], "overlayId": "1"}
                                   ]
        postGmsRestSession(tail_url="gms/overlays/association", post_data=apply_test_overlay_1_data)
        time.sleep(100)


        info = self.spsessions[0].execute("show tunnel")

        self.step.genStep("Make sure that Overlay Stickiness is enabled on HUB.")
        self.spsessions[0].execute("system enforce-overlay enable")
        time.sleep(15)

        self.step.genStep("Make sure that ping from tgD [behind spoke2] to tgA [behind Hub] is successful.")
        pinging(src_tg=self.tgd1, dst_tg=self.tga1)
        time.sleep(30)
        self.step.genStep("get icmp flows")
        flows_2 = applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        self.step.genStep("get icmp flow details for id and seq")
        logger.info(flows_2)
        flowsdetails_2= self.verifySaasUserdefinedAppInFlowsParameters(flows_2, arg1='to_offshore6-ecvd_test_overlay_1',arg2='Icmp')
        id=flowsdetails_2[0]
        seq=flowsdetails_2[1]
        flows_details_ex_2=applianceGet("flowDetails2/?id=%s&seq=%s"%(id,seq))
        rx_action_2 = self.getParaValueInGeneralRoute(flows_details_ex_2, para_key='Rx Action')

        self.step.genStep("rx_action_2:%s" % (rx_action_2))
        assert_true('to_offshore6-ecvd_test_overlay_1' in rx_action_2)

        pingAbort(src_tg=self.tgd1)
        time.sleep(5)
        self.spsessions[0].execute("active-flows reset-all")
        time.sleep(10)

        self.step.genStep("Make sure that SSH session from tgd [behind spoke2] to tgA [behind Hub] is successful")
        self.step.genStep("start traffic from tgd1 to tga1.")
        sendTrafficsOnPortsByTcpPerf(self.tga1, self.tgd1, ports=['2481'])
        time.sleep(5)
        self.step.genStep("get tcp flows")
        flows = applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        rx_action_1 = ''
        lan_routing_1 = ''
        priority_in_map_1 = ''

        self.step.genStep("get tcp flow details for id and seq")
        flowsdetails_1 = self.getAppointedflowDetail(flows, port=2481, id_i=0, seq_i=0)

        rx_action_1 = self.getParaValueInGeneralRoute(flowsdetails_1, para_key='Rx Action')
        tx_action_1= self.getParaValueInGeneralRoute(flowsdetails_1, para_key='Tx Action')

        self.step.genStep("rx_action_1:%s" % (rx_action_1))
        assert_true('to_offshore6-ecvd_test_overlay_1' in rx_action_1)

        self.step.genStep("tx_action_1:%s" % (tx_action_1))
        assert_true('to_offshore6-ecvd_test_overlay_1' in tx_action_1)
        time.sleep(1)


        self.step.genStep("sotp sending traffic.")
        abortSendTrafficsByTcpPerf(self.tga1, self.tgd1)
        self.spsessions[0].execute("active-flows reset-all")
        time.sleep(10)

        self.step.genStep("Make sure UDP traffic from tgD [behind spoke2] to tgA[behind Hub] is successful")
        sendTrafficsOnPortsByIperf(server_tg_infos=self.tga1, client_tg_infos=self.tgd1, ports=['2481'], protocol='udp', bw='5M', duration=20)
        time.sleep(10)
        self.step.genStep("get udp flows")
        flows_3 = applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        self.step.genStep("get udp flow details for id and seq")
        flowsdetails_3 = self.getAppointedflowDetail(flows_3, port=2481, id_i=0, seq_i=0)
        rx_action_3 = self.getParaValueInGeneralRoute(flowsdetails_3, para_key='Rx Action')
        tx_action_3 = self.getParaValueInGeneralRoute(flowsdetails_3, para_key='Tx Action')
        self.step.genStep("rx_action_3:%s" % (rx_action_3))
        assert_true('to_offshore6-ecvd_test_overlay_1' in rx_action_3)

        self.step.genStep("tx_action_3:%s" % (tx_action_3))
        assert_true(tx_action_3==None)
        time.sleep(1)

        abortSendTrafficsByIperf(server_tg_infos=self.tga1, client_tg_infos=self.tgd1)
        self.spsessions[0].execute("active-flows reset-all")
        time.sleep(10)

        self.step.genStep("Make sure enforce overlay is disabled on Hub")
        self.spsessions[0].execute("system enforce-overlay disable")
        time.sleep(10)

        self.step.genStep("Make sure that ping from tgD [behind spoke2] to tgA [behind Hub] is successful.")
        pinging(src_tg=self.tgd1, dst_tg=self.tga1)
        time.sleep(5)
        self.step.genStep("get icmp flows")
        flows_4 = applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        self.step.genStep("get icmp flow details for id and seq")

        flowsdetails_4= self.verifySaasUserdefinedAppInFlowsParameters(flows_4, arg1='to_offshore6-ecvd_test_overlay_1',arg2='Icmp')
        id_4 = flowsdetails_4[0]
        seq_4 = flowsdetails_4[1]
        flows_details_ex_4 = applianceGet("flowDetails2/?id=%s&seq=%s" % (id_4, seq_4))
        rx_action_4 = self.getParaValueInGeneralRoute(flows_details_ex_4, para_key='Rx Action')

        self.step.genStep("rx_action_4:%s" % (rx_action_4))
        assert_true('to_offshore6-ecvd_test_overlay_1' in rx_action_4)


        pingAbort(src_tg=self.tgd1)
        self.spsessions[0].execute("active-flows reset-all")
        time.sleep(10)

        self.step.genStep("Make sure that SSH session from tgD [behind spoke2] to tgA [behind Hub] is successful")
        self.step.genStep("start traffic from tgd1 to tga1.")
        sendTrafficsOnPortsByTcpPerf(self.tga1, self.tgd1, ports=['2481'])
        time.sleep(5)

        self.step.genStep("get tcp flows")
        flows_5 = applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        self.step.genStep("get tcp flow details for id and seq")
        flowsdetails_5 = self.getAppointedflowDetail(flows_5, port=2481, id_i=0, seq_i=0)

        rx_action_5 = self.getParaValueInGeneralRoute(flowsdetails_5, para_key='Rx Action')
        tx_action_5 = self.getParaValueInGeneralRoute(flowsdetails_5, para_key='Tx Action')

        self.step.genStep("rx_action_1:%s" % (rx_action_5))
        assert_true('to_offshore6-ecvd_test_overlay_1' in rx_action_5)

        self.step.genStep("tx_action_1:%s" % (tx_action_5))
        assert_true('to_offshore6-ecvd_test_overlay_1' in tx_action_5)
        time.sleep(1)


        self.step.genStep("sotp sending traffic.")
        abortSendTrafficsByTcpPerf(self.tga1, self.tgd1)
        self.spsessions[0].execute("active-flows reset-all")
        time.sleep(10)

        self.step.genStep("Make sure UDP traffic from tgD [behind spoke2] to tgA[behind Hub] is successful")
        sendTrafficsOnPortsByIperf(server_tg_infos=self.tga1, client_tg_infos=self.tgd1, ports=['2481'], protocol='udp',bw='5M', duration=20)
        time.sleep(5)

        self.step.genStep("get udp flows")
        flows_6 = applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        self.step.genStep("get udp flow details for id and seq")
        flowsdetails_6 = self.getAppointedflowDetail(flows_6, port=2481, id_i=0, seq_i=0)
        rx_action_6 = self.getParaValueInGeneralRoute(flowsdetails_6, para_key='Rx Action')
        tx_action_6= self.getParaValueInGeneralRoute(flowsdetails_6, para_key='Tx Action')

        self.step.genStep("rx_action_6:%s" % (rx_action_6))
        assert_true('to_offshore6-ecvd_test_overlay_1' in rx_action_6)

        self.step.genStep("tx_action_6:%s" % (tx_action_6))
        assert_true(tx_action_6 == None)


        abortSendTrafficsByIperf(server_tg_infos=self.tga1, client_tg_infos=self.tgd1)


        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("Delete a route on offshore6vxa.")
            routes_configured_data={"prefix":{}}
            appliancePost("subnets3/configured", routes_configured_data)

            self.step.genStep("Delete Overlay.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()

            self.step.genStep("Delete offshore6vxa as hub")
            post_data = {"id": self.nepk['offshore6-ecva'], "networkRole": 0}
            postGmsRestSession("appliance/networkRoleAndSite?nePk="+self.nepk['offshore6-ecva'], post_data)


            pingAbort(src_tg=self.tgd1)
            abortSendTrafficsByTcpPerf(self.tga1, self.tgd1)
            abortSendTrafficsByIperf(server_tg_infos=self.tga1, client_tg_infos=self.tgd1)

            self.spsessions[0].execute("active-flows reset-all")
            time.sleep(10)

            self.step.genStep("Make sure that Overlay Stickiness is enabled on HUB.")
            self.spsessions[0].execute("system enforce-overlay enable")
            time.sleep(10)

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)












