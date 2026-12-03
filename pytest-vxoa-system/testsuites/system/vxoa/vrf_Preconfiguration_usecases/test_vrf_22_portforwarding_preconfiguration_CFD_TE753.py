import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import base64

pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_22_portforwarding_preconfiguration_CFD_TE753
]
class Testvrf22portforwardingpreconfigurationCFDTE753(SystemVxoaVrfPreconfigurationtemp,TestCase):
    """
    Jira ID: VXOA-60377
    CFD: GMS-19591
    TE-753: Inbound port forward via preconfig file with source interface is "any"
    Add pre configuration.
    Apply configuration to appliance.
    verify dnat rules.
    author: Daneswari
    """
    def init(self):
        sp_name = self.drive_data["hostName"][0]
        self.step = StepGenerator(self.__class__.__doc__)
        self.preconfig_res = None
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['hostName'] == sp_name:
                self.app_info = [app['serial'].replace("-",''), app['id']]
                break
        self.step.genStep("Appliance details to apply preconfig: %s"%self.app_info)
        self.app = ApMgmGlobals.getApplianceByIndex(sp_name)
        self.spsession = ApplianceSession(self.app)
        #preconfig data.
        pre_confg_data = """inboundPortForwarding:
        portForwardingRules:
          - sourceIpSubnet: <redacted-ip>/32
            destinationIpSubnet: <redacted-ip>/32
            translate: true
            destinationPortRange: 0
            destinationProtocol: icmp
            translateIp: <redacted-ip>
            translatePortRange: 0
            sourceInterface: any
            segment: Default
            comment: template test 2"""
        #Need to decode the yaml data read from file.
        with open("temp.yaml", 'w') as fw:
            fw.write(pre_confg_data)
        with open("temp.yaml", "r") as file_des:
            encoded_string = "data:application/octet-stream;base64," + base64.b64encode(file_des.read().encode()).decode()
        with open("temp.yaml", 'w') as fw:
            fw.write(encoded_string)
        with open('temp.yaml', 'r') as f:
            self.configData = f.read().split(',')[1]

    def test_vrf_22_portforwarding_preconfiguration_CFD_TE753(self):
        self.init()
        #data to post for precofiguration
        data = {
                "name": "CFD_auto_TE753",
                "serialNum": self.app_info[0], #should be appliance serial num
                "tag": "",
                "comment": "",
                "autoApply": False,
                "configData": self.configData
        }
        self.step.genStep("Post pre configuration data")
        self.preconfig_res = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, data)
        self.step.genStep("Apply preconfiguration to already aproved appliance")
        postGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfig_res["id"], self.app_info[1]), {})
        self.step.genStep("Verify the status of preconfiguration after 5 sec:")
        time.sleep(5)
        status=getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfig_res["id"])["completionstatus"]
        #status = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION+"/%s/apply"%self.preconfig_res["id"])
        assert_true(status)
        self.step.genStep("Verify port forworing rule: it should have valid interface or any. but not <name not found>")
        self.spsession.execute('en')
        self.spsession.execute('conf t')
        dnat_rules = self.spsession.execute('sh system dnat-rules')
        matched_error = None
        if re.search("icmp.*172\.16\.1\.2.*", dnat_rules):
            matched_error = re.findall("icmp.*172\.16\.1\.2.*\<name not found\>", dnat_rules)
            self.step.genInfo("Matched String:" + str(matched_error))
        assert_equal(matched_error, [], "<name not found> message under interface in dnat rules or rule itself not there")

    def tearDown(self):
        """
        Remove added pre config
        delete dnat rule added by preconfig
        remove temp.yaml

        :return:
        """
        self.step.genStep("Remove temp.yaml file created")
        os.remove('temp.yaml')
        if self.preconfig_res:
            #delete dnat rule added by preconfig
            self.step.genStep("clear dnat rules")
            self.spsession.execute('system dnat-rules delete')
            #Delete pre configuration.
            self.step.genStep("Remove added pre config")
            deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID %self.preconfig_res["id"])
