import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import base64


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_CFD_TE_1124_preconfiguration_edgeha
]
class TestPreConfigurationEdgeHA(SystemVxoaTemp, TestCase):
    """
    VXOA-XXXX: Automation of issue: GMS-25567
    author: Daneswari

    Category/group:Switching
    Feature:Feature: Edge HA, Pre-configuration
    CFD: GMS-25567 and TE-1124
    Supported version: 9.x

    Description : Pre-Configuration UDP Port Assignment for  EdgeHA
    steps:
     1)Configure EDGE HA using pre-configrtion.
     2) Write pre_configuration file for SP1 and SP2
     3) Don't mention ipsecUdpPort filed while configuring HA
     4) There should be no alarms saying manually configred same ipsec udp ports
     5) Expected to configure properly by incrementing the port.

    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.base_init()
        self.ha_apps = self.drive_data['HA_appliances']
        self.nepk1 = None
        self.old_app1_deployment = None
        self.nepk2 = None
        self.old_app2_deployment = None

    def test_CFD_TE_1124_preconfiguration_edgeha(self):
        self.preconfig_res = None
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.app_info = {}
        for app in appliances:
            if app['hostName'] in self.ha_apps:
                #self.app_info.append([app['serial'].replace("-", ''), app['id'], app['hostName']])
                self.app_info[app['hostName']] = [app['serial'].replace("-", ''), app['id']]

        self.nepk1 = self.app_info[self.ha_apps[0]][1]
        self.nepk2 = self.app_info[self.ha_apps[1]][1]
        self.old_app1_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk1))
        self.old_app2_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk2))

        self.step.genStep("Appliance details to apply preconfig: %s" % self.app_info)
        # preconfig data.

        pre_confg_data_sp1 = f"""deploymentInfo:
  deploymentMode: inline-router
  totalOutboundBandwidth: 200000
  totalInboundBandwidth: 200000
  passThroughShapedTraffic:
    outboundMaxBandwidth: 10000000

  deploymentInterfaces:

    - interfaceName: lan0
      interfaceLabel: Data
      interfaceType: lan
      ipAddressMask: <redacted-ip>/24
      
    - interfaceName: wan0
      interfaceLabel: INET1
      interfaceType: wan
      interfaceComment: wan interface
      ipAddressMask: <redacted-ip>/24
      nextHop: <redacted-ip>
      outboundMaxBandwidth: 5000
      inboundMaxBandwidth: 5000
      firewallMode: All
      behindNat: none

  haConfig:
    haPeerSerial: {self.app_info[self.ha_apps[1]][0]}
    haPeerHostname: {self.ha_apps[1]}
    haIpPool: <redacted-ip>/24
    haSubnetMask: 30
    hav6IpPool: <redacted-ip>/112
    hav6SubnetMask: 126
    haVlanStart: 100
    haInterface: wan1
    haInterfaceOrder: MPLS1,INET1
    haPeerInterfaceInfo:
    - interfaceLabel: MPLS1
      outbound: 2000
      inbound: 2000     
    - interfaceLabel: INET1
      outbound: 2000
      inbound: 2000"""

        pre_confg_data_sp2 = f"""deploymentInfo:
        deploymentMode: inline-router
        totalOutboundBandwidth: 200000
        totalInboundBandwidth: 200000
        passThroughShapedTraffic:
          outboundMaxBandwidth: 10000000

        deploymentInterfaces:

          - interfaceName: lan0
            interfaceLabel: Data
            interfaceType: lan
            ipAddressMask: <redacted-ip>/24

          - interfaceName: wan0
            interfaceLabel: INET1
            interfaceType: wan
            interfaceComment: wan interface
            ipAddressMask: <redacted-ip>/24
            nextHop: <redacted-ip>
            outboundMaxBandwidth: 5000
            inboundMaxBandwidth: 5000
            firewallMode: All
            behindNat: none

        haConfig:
          haPeerSerial: {self.app_info[self.ha_apps[0]][0]}
          haPeerHostname: {self.ha_apps[0]}
          haIpPool: <redacted-ip>/24
          haSubnetMask: 30         
          hav6IpPool: <redacted-ip>/112         
          hav6SubnetMask: 126         
          haVlanStart: 100
          haInterface: wan1
          haInterfaceOrder: MPLS1,INET1
          haPeerInterfaceInfo:
          - interfaceLabel: MPLS1
            outbound: 2000
            inbound: 2000     
          - interfaceLabel: INET1
            outbound: 2000
            inbound: 2000"""

        # Need to decode the yaml data read from file.
        self.configData = []
        for pre_data in [pre_confg_data_sp1, pre_confg_data_sp2]:
            with open("temp.yaml", 'w') as fw:
                fw.write(pre_data)
            with open("temp.yaml", "r") as file_des:
                encoded_string = "data:application/octet-stream;base64," + base64.b64encode(
                    file_des.read().encode()).decode()
            with open("temp.yaml", 'w') as fw:
                fw.write(encoded_string)
            with open('temp.yaml', 'r') as f:
                self.configData.append(f.read().split(',')[1])

        data1 = {
                "name": "test_preconfig_sp1",
                "serialNum": self.app_info[self.ha_apps[0]][0], #should be appliance serial num
                "tag": "",
                "comment": "",
                "autoApply": False,
                "configData": self.configData[0]
        }
        data2 = {
                "name": "test_preconfig_sp2",
                "serialNum": self.app_info[self.ha_apps[1]][0], #should be appliance serial num
                "tag": "",
                "comment": "",
                "autoApply": False,
                "configData": self.configData[1]
        }

        self.step.genStep("Post pre configuration data")
        self.preconfig_res1 = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, data1)
        self.preconfig_res2 = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, data2)
        self.step.genStep("Apply preconfiguration to already approved appliance")
        postGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfig_res1["id"], self.app_info[self.ha_apps[0]][1]), {})
        postGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfig_res2["id"], self.app_info[self.ha_apps[1]][1]), {})
        self.step.genStep("Verify the status of preconfiguration after 5 sec:")
        time.sleep(5)
        status1=getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfig_res1["id"])["completionstatus"]
        status2=getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfig_res2["id"])["completionstatus"]
        assert_true(status1, "Unable to apply preconfig for ECV-A")
        assert_true(status2, "Unable to apply preconfig for ECV-B")
        
        self.step.genStep("Verify there are no alarms related to same IPSec UDP port")
        alarms = self.spsession[self.ha_apps[1]].execute("show alarms")
        assert_true("same IPSec UDP port" not in alarms)

    def tearDown(self):
        try:
            self.step.genStep("Revert the deployment changes")
            self.deleteHAgroup()
            cmds =[i for i in self.sps[0]['init_script'].split('\r\n') if 'system router' in i] #ecva
            [self.spsession[self.ha_apps[0]].execute(i) for i in cmds]
            cmds =[i for i in self.sps[1]['init_script'].split('\r\n') if 'system router' in i] #ecvb
            [self.spsession[self.ha_apps[1]].execute(i) for i in cmds]
            self.step.genStep("Remove temp.yaml file created")
            os.remove('temp.yaml')
            if self.preconfig_res1:
                # Delete pre configuration.
                self.step.genStep("Remove added pre config")
                deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfig_res1["id"])
            if self.preconfig_res2:
                # Delete pre configuration.
                self.step.genStep("Remove added pre config")
                deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfig_res2["id"])
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
