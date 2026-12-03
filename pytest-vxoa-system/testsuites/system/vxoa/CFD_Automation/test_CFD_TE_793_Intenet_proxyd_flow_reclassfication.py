import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

from api.common.cli_dependency import *

from api.common.gmsrestsession import *

#from tools.gmsrestsession import GmsRest



pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_793_internet_proxyd_flow_reclassfication
]

class TesttcCFDTE793InternetProxydFlowReclassfication(SystemVxoaTemp, TestCase):
    """
    VXOA-60541: test_CFD_TE_793_internet_proxyd_flow_reclassfication
    CFD: TE-793/VXOA-57812/59452: proxy'd_flow_re-classfication
    author: jkumar
    BIO with the ACL matches the outlook traffic with Hub & Spoke Topology and Traffic class 2.
    BIO with the Match everything ACL traffic with Hub & Spoke Topology and Traffic class 4.
    <redacted-ip>/8 subnet traffic as the internet traffic by removing it from the internal subnet list.
    Verification
    =================
    The Flow should be internet proxy'd flow on the second BIO with Traffic class 2.
    Sending the proxy'd flow to squid server installed on the tga2 from the tgc "curl http://www.outlook.com -x http://tga2-eth1-ip:3128"
    and Verify the flow details for the Web Proxy Detected,Internet flow.Traffic Class.
    Features Covered: Web Proxy'd Internet Flow, Flow ReClassfication, AVC.
    """
    def configureInternalSubnet(self, subnet_data=None):
        self.step.genStep("Configure internal subnets")
        if subnet_data is None:
            subnet_data = {
                "ipv4": [
                    (lab_credentials.get('ip_2851') + "/16"),
                    (lab_credentials.get('ip_3021') + "/16"),
                    (lab_credentials.get('ip_2905') + "/12"),
                    (lab_credentials.get('ip_0449') + "/8")]
            }
        #self.step.genStep(subnet_data)
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        self.step.genInfo(res)
        time.sleep(5)

    def __createBIO(self, BIOdetail=None):
        self.step.genStep("Creating overlays")
        if BIOdetail is None:
            BIOdetail = {'name': "Catchall",
                       'wanPorts': {"primary": ['1', '2'], "backup": []},
                       'boostTraffic': True,
                       'zoneId': 0,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")

    def __GetFlowDetail(self, netpk=None, src=None, dst=None, protocol=None, port=None, vrf1=None, vrf2=None,
                      dscp="any", zone1=None, zone2=None, nouptime=None, dest_port=None, uptime=None,
                      start_time=None, end_time=None, application=None):
        # get specific flow details with sequence id and flow id
        if uptime and start_time and end_time:
            self.url = "flow?" + "nepk=" + netpk + "&ip1=" + src + "&ip2=" + dst + "&port2=" + dest_port + "&termStartTime=" + str(
                start_time) + "000&termEndTime=" + str(
                end_time) + "000&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol=tcp&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=falsec&uptime=termCustom&&bytes=total&duration=any&&maxFlows=10000&_=1636524414110"
        else:
            self.url = "flow?" + "nePk=" + netpk + "&ip1=" + src + "&ip2=" + dst + "&port2=" + dest_port + "&ipEitherFlag=true&portEitherFlag=true" + "&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=term5m&bytes=total&duration=any"
        logger.info(self.url)
        self.af1 = getGmsRestSession(self.url)
        logger.info(self.af1)
        if len(self.af1["flows"]) >= 1:
            for i in self.af1["flows"]:
                if dst in i:
                    id = i[0]
                    seq = i[1]
                    break
                else:
                    return False
            self.getflowurl = "flow/flowDetails2?" + "nePk="+netpk + "&id=" + str(id) + "&seq=" + str(seq)
            self.af2 = getGmsRestSession(self.getflowurl)
            logger.info(self.af2)
            return self.af2
        else:
            logger.info("Flow not found")
            return False

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.base_init()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[2]
        self.nepks = [self.getApplianceID(self.sp1['name']), self.getApplianceID(self.sp2['name'])]
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata_VXOA_56117.csv")
        self.traffic_endpoints = self.drive_data['traffic_endpoints']
        self.localtg1sess = createSpecificTgInfos([self.traffic_endpoints[1]], 'full')[0]["tgsess"]
        self.BIO1="Critical_Apps"
        BIOdetail = {'name': self.BIO1,
                     'wanPorts': {"primary": ['1'], "backup": []},
                     "topology": {"topologyType": 2, "hubs": [self.nepks[0]], "useRegions": False},
                     'boostTraffic': True,
                     'zoneId': 0,
                     "trafficClass": "2",
                     'overlayFallbackOption': '1',
                     "match": {
                         "overlayAcl": "{\"data\":{\"Overlay_Critical_Apps\":{\"entry\":{\"1000\":{\"application\":\"Office365Exchange\",\"permit\":true,\"comment\":\"\"},\"1010\":{\"application\":\"Office365ExchangeDefault\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
                     },
                     "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     "hubInternetPolicies": {
                         self.nepks[0]: {
                             "policyList": ["local_breakout"],
                             "localBreakout": {
                                 "primary": ["2"]
                             }}
                     }}

        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        self.BIO2= "CatchAll"
        BIOdetail2 = {'name': self.BIO2,
                     'wanPorts': {"primary": ['1'], "backup": []},
                     "topology": {"topologyType": 2, "hubs": [self.nepks[0]], "useRegions": False},
                     'boostTraffic': True,
                     'zoneId': 0,
                     "trafficClass": "4",
                     'overlayFallbackOption': '1',
                     "match": {
                         "overlayAcl": "{\"data\":{\"Overlay_CatchAll\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
                     },
                     "internetPolicy": {"policyList": [ "backhaul_via_overlay"],
                                 "localBreakout": {"primary": ["2"], "backup": []}},
                     "hubInternetPolicies": {
                                            self.nepks[0]: {
                                                "policyList": ["backhaul_via_overlay", "local_breakout"],
                                                "localBreakout": {
                                                    "primary": ["2"]
                                                }}
                                        }}

        self.__createBIO(BIOdetail=BIOdetail2)
        self.applyBIO(BIO=self.BIO2, sps=[self.sp1, self.sp2])
        subnet = {
            "ipv4": [
                (lab_credentials.get('ip_2851') + "/16"),
                (lab_credentials.get('ip_3021') + "/16"),
                (lab_credentials.get('ip_2905') + "/12")
                ]
        }

        self.configureInternalSubnet(subnet_data=subnet)
        time.sleep(60)


    def test_CFD_TE_793_internet_proxyd_flow_reclassfication(self):
        self.step.genStep("curl http://www.outlook.com -x http://" +self.tb_params["autovrf-tga2-eth1"] + ":3128")
        self.localtg1sess.execute("curl http://www.outlook.com -x http://"+self.tb_params["autovrf-tga2-eth1"]+":3128")

        time.sleep(30)
        out = self.__GetFlowDetail(netpk=self.nepks[1], src=self.tb_params["autovrf-tgc2-eth1"], dst=self.tb_params["autovrf-tga2-eth1"],
                       dest_port="3128")
        self.step.genStep("verify it is outlook application ")
        #assert_true("Office365Exchange" in out[0]["General"]["Route"][7]["Application"])
        self.step.genStep("verify it is Internet flow")
        #assert_true("Yes", out[0]["General"]["Route"][20]["Internet flow"])
        flag = 0
        for i in out[0]["General"]["Route"]:
            if i.get("Internet flow"):
                assert_equal("Yes", i["Internet flow"])
                flag += 1
            if i.get("Application"):
                assert_true("Office365Exchange" in i["Application"])
                flag += 1
        assert_true(flag == 2, "Unable to verify either Application or Internet flow")
        flag = 0
        self.step.genStep("verify it is proxy'd flow ")
        #assert_true("Yes", out[0]["General"]['Stats'][17]['Web Proxy Detected'])
        for i in out[0]["General"]["Stats"]:
            if i.get("Web Proxy Detected"):
                assert_equal("Yes", i["Web Proxy Detected"])
                flag = 1
        assert_true(flag == 1, "Unable to verify Web Proxy Detected field")
        flag = 0
        self.step.genStep("verify Traffic class is 2")
        #assert_equal(2, out[0]["General"]["QoS"][2]["Traffic Class Configured"])
        for i in out[0]["General"]["QoS"]:
            if i.get("Traffic Class Configured"):
                assert_equal(2, i["Traffic Class Configured"])
                flag = 1
        assert_true(flag == 1, "Unable to verify Traffic Class Configured field")

    def tearDown(self):
        try:
            self.configureInternalSubnet()
            self.removeBIO()
            self.localtg1sess.close()

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

