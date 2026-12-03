import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from ruamel.yaml import YAML

pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_21_Preconfiguration_verification
]
class testvrf21Preconfigurationverification(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21197:Pre-configuration Feature for VRF
    author: Natasha
    """


    def init(self):
        if self.beyond954:
            self.step.genStep("adding ikePrf and  ipsecSuiteB in yaml file for 9.5.4 template change")
            yaml = YAML()
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test20Ymal') as file:
                documents = yaml.load(file)
                if 'shapeInboundTraffic' in documents['deploymentInfo']:
                    del documents['deploymentInfo']['shapeInboundTraffic']
                if self.beyond960:
                    for i in range(len(documents['localRoutes']['routes'])):
                        documents['localRoutes']['routes'][i].update({'routeLabel': 'Internet'})
                    for i in range(len(documents['segmentLocalRoutes'][0]['routes'])):
                        documents['segmentLocalRoutes'][0]['routes'][i].update({'routeLabel': 'Internet'})
                documents['deploymentInfo']['serverPerSegment'] = False
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test20Ymal', 'w') as file:
                documents = yaml.dump(documents, file)
        self.step.genStep("Encode 'Test20Ymal' template file with natMode as invalid string")
        self.encodeConfigdata(tempFile='Test20Ymal')


        self.step.genStep("Fetch Seg ID for RED segment")
        seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"
        self.DefsegId = int(seg.split('(')[1].replace(")", ""))

        self.step.genStep("Fetch Seg ID for RED segment")
        seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"
        self.segId = int(seg.split('(')[1].replace(")", ""))

        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = ''

        self.step.genStep("Fetch NEPK ID for appliance to which Template is applied")
        for appliance in self.appliances:
            if self.drive_data["hostName"][0] in appliance['hostName']:
                self.nepks = appliance['id']

    def test_vrf_21_Preconfiguration_verification(self):

        self.init()

        self.step.genStep("Create Template file in Orch.")
        preconfigdata = {
            "name": "Test1",
            "serialNum": self.drive_data["serialno"][0],
            "tag": "",
            "comment": "",
            "autoApply": False,
            "configData": self.configData
        }
        self.step.genStep(" Validate Template for given appliance")
        responce = self.validateTemplate(GmsRestURL.GMS_PRECONFIGURATION_VALIDATION, preconfigdata)

        self.step.genStep("Verify its a  request with satus code:200")
        assert_equal(responce.status_code, 200)

        id = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, preconfigdata)
        time.sleep(10)
        self.preconfigId = id['id']
        time.sleep(10)

        self.step.genStep("Verify the Template Status is not finished ('False') before applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_false(complitionStatus)


        self.step.genStep("Apply Template created to appliance ecva")
        id = postGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfigId, self.nepks), {})
        time.sleep(90)

        self.step.genStep("Verify the Template Status is finished ('True') after applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_true(complitionStatus)

        self.step.genStep("Validate lo")
        ret = getGmsRestSession(GmsRestURL.APPLIANCE_LOOPBACK % self.nepks)
        assert_equal(list(ret.keys()).sort(),['lo2','lo1'].sort())
        assert_equal(ret['lo2']['ipaddr'],(lab_credentials.get('ip_3023')))
        assert_equal(ret['lo2']['vrf_id'], 0)
        assert_equal(ret['lo1']['ipaddr'],(lab_credentials.get('ip_3022')))
        assert_equal(ret['lo1']['vrf_id'], self.segId)
        appliancePostBySp("/virtualif/loopback", {}, self.sp1)
        time.sleep(30)

        self.step.genStep("Validate peerlist")
        ret = getGmsRestSession('appliance/peerPriorityList?nePk=%s&cached=true' % self.nepks)
        assert_equal(list(ret['peerlist'].keys()), ["hostName1", "hostName2"])
        assert_equal(ret['peerlist']['hostName1']["peer_weight"],1)
        assert_equal(ret['peerlist']['hostName2']["peer_weight"],2)
        appliancePostBySp('peerPriorityList2/config', {}, self.sp1)
        time.sleep(30)

        self.step.genStep("Validate linkAggregation")
        ret = getGmsRestSession('linkAggregation?nePk=%s&cached=true' % self.nepks)
        assert_equal(list(ret.keys()), ["blan0"])
        assert_equal(ret["blan0"]["portlist"],"lan7,lan8,lan9,lan10")
        appliancePostBySp('virtualif/linkBonding/config', { }, self.sp1)
        time.sleep(30)

        self.step.genStep("Validate customApplianceTags")
        ret = getGmsRestSession('customApplianceTags?nePk=%s&cached=true' % self.nepks)
        tagvalue = 0
        tag = 0
        for tag in list(ret.keys()):
            if ret[tag]["name"] == "key1":
                tagvalue = ret[tag]["value"]
                break
        assert_equal(tagvalue, 'value1')
        ret[tag]['name'] = ""
        ret[tag]['value'] = ""
        appliancePostBySp('customApplianceTags',ret, self.sp1)
        time.sleep(30)

        self.step.genStep("Validate flowRedirection")
        ret = applianceGetBySp('flowRedirection/config',self.sp1)
        peerIP1 = 0
        peerIP2 = 0
        for config in ret['peerIPStatusList']:
            if config["peerIP"] == (lab_credentials.get('ip_0514')):
                peerIP1=1
            if config["peerIP"] == (lab_credentials.get('ip_0517')):
                peerIP2 = 1
        assert_equal(peerIP1, 1)
        assert_equal(peerIP2, 1)
        assert_equal(ret["flow_redir"], True)
        appliancePostBySp(GmsRestURL.FLOWREDIRECTION_CONFIG, {}, self.sp1)
        time.sleep(30)

        self.step.genStep("validate IPSLA.")
        ret = getGmsRestSession(RestURL.IPSLA_CONFIG_MANAGERS + "?nePk="+self.nepks)
        assert_true(ret['MGR_http-monitor_1']["operation"]["OPR_http-monitor_2"]['http-monitor-url'] in "www.google.com,www.yahoo.com")
        assert_true(ret['MGR_http-monitor_1']["operation"]["OPR_http-monitor_2"]["http-timeout"],"60")
        assert_true(ret['MGR_http-monitor_1']["operation"]["OPR_http-monitor_2"]["loss-up-thresh"],"0")
        assert_true(ret['MGR_http-monitor_1']["operation"]["OPR_http-monitor_2"]["dn-thresh"],"30")
        assert_true(ret['MGR_http-monitor_1']["operation"]["OPR_http-monitor_2"]["rtt-up-thresh"],"0")
        assert_true(ret['MGR_http-monitor_1']["operation"]["OPR_http-monitor_2"]["ka"],"1")
        assert_true(ret['MGR_http-monitor_1']["operation"]["OPR_http-monitor_2"]["rtt-dn-thresh"],"0")
        assert_true(ret['MGR_http-monitor_1']["operation"]["OPR_http-monitor_2"]["port-name"],"mgmt0")
        assert_true(ret['MGR_http-monitor_1']["operation"]["OPR_http-monitor_2"]["sample-int"],"300")
        assert_true(ret['MGR_http-monitor_1']["operation"]["OPR_http-monitor_2"]["up-thresh"],"3")
        assert_true(ret['MGR_http-monitor_1']["operation"]["OPR_http-monitor_2"]["type"],"http-monitor")
        assert_true(ret['MGR_http-monitor_1']["upAction"] == "def-alarm"),
        assert_true(ret['MGR_http-monitor_1']["downAction"] == "alarm")
        assert_true(ret['MGR_http-monitor_1']["enable"])
        assert_true(ret['MGR_http-monitor_1']["comment"]=="http/https monitor")
        assert_true(ret['MGR_http-monitor_1']["interval"]=="30")
        time.sleep(30)

        self.step.genStep("Remove all IPSLA.")
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, {}, self.sp1)
        time.sleep(30)

        self.port_configuration = [
            {
                "srcSubnet": (lab_credentials.get('ip_0507') + "/32"),
                "destSubnet": (lab_credentials.get('ip_3060') + "/32"),
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }]
        self.verify_port_forwarding(self.nepks, self.port_configuration)
        time.sleep(30)

        self.step.genStep("Verify the PT created as per Template")
        count = 0
        pt_tunnel = []
        output = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_PASSTHROUGH_TUNNELS % self.nepks)
        time.sleep(10)
        for pt in list(output.keys()):
            if output[pt]['alias'] in ["passthrough_tunnel_no_encap"]:
                pt_tunnel.append(pt)
                count = count + 1
                time.sleep(10)
        assert_equal(count, 1)
        self.step.genStep("Delete PassThrough Tunnel if created")
        self.deletePassthroughTunnel(pt_tunnel)
        time.sleep(30)

        self.step.genStep("Remove Preconfig.")
        deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)
        time.sleep(10)

        self.step.genStep("Delete static route for def and non-def segment")
        url = "subnets3/configured/vrfs/" + str(self.DefsegId)
        post_data = {"prefix": {}}
        appliancePostBySp(url, post_data, self.sp1)
        time.sleep(10)

        url = "subnets3/configured/vrfs/" + str(self.segId)
        post_data = {"prefix": {}}
        appliancePostBySp(url, post_data, self.sp1)
        time.sleep(10)

        self.step.genStep("Delete the Inbound Port Forwarding Rules")
        port_configuration = []
        postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING2 % self.nepks, port_configuration)
        time.sleep(10)




    def verify_port_forwarding(self, nepk, port_configuration):
        logging.info("Verify DMZ configuration.")
        for i in range(20):
            current_port_forwarding = getGmsRestSession(GmsRestURL.GMS_PORTFORWARDING % nepk)
            destSubnet = [x['destSubnet'] for x in current_port_forwarding]
            self.step.genInfo("Current portForwarding: %s, expected portForwarding: %s" % (current_port_forwarding, port_configuration))
            if len(port_configuration) == 0:
                if len(destSubnet) == 0:
                    self.step.genInfo("Pass: expected no portForwarding configured")
                    return True
            elif destSubnet[0] == port_configuration[0]['destSubnet']:
                self.step.genInfo("Pass: portForwarding configured")
                return True
            time.sleep(5)
        self.step.genInfo("Fail: portForwarding is not configured correctly")
        return False
