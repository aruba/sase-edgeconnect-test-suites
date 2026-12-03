import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import base64
from ruamel.yaml import YAML

pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_26_Preconfiguration_dep_conf_TE1308
]
class test_vrf_26_Preconfiguration_dep_conf_TE1308(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    TE-1308(Validating GMS-30175)
    Preconfiguration - GMS-30175: EdgeHA deployment via preconfigure failing
    Test case 1: Create a YAML file for the deployment configuration with vlan tagged dhcp wan interface
    Here wan2.50 interface has DHCP configuration (ipAddressMask and nexthop fields are left blank)
    Test case 2: Create a YAML file for the deployment configuration with vlan tagged wan interface with static ip address same as below.
    Here wan4.100 interface has static ip address configuration (ipAddressMask and nexthop fields are filled with IP Address).
    Test case 3: Create a YAML file for the deployment configuration with untagged DHCP wan interface.
    Here wan3 interface is dhcp interface and has no vlan tag (ipAddressMask and nexthop fields are left blank).
    author: Natasha
    """


    def init(self):
        if self.beyond920:
            yaml = YAML()
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test23Ymal') as file:
                documents = yaml.load(file)
                if self.beyond962:
                    if 'shapeInboundTraffic' in documents['deploymentInfo']:
                        documents['deploymentInfo']['serverPerSegment'] = False
                elif self.beyond954:
                    if 'shapeInboundTraffic' in documents['deploymentInfo']:
                        del documents['deploymentInfo']['shapeInboundTraffic']
                        documents['deploymentInfo']['serverPerSegment'] = False
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test23Ymal','w') as file:
                documents = yaml.dump(documents,file)

        self.step.genStep("Encode 'Test3Ymal' template file tunnelConfiguration module")
        self.encodeConfigdata(tempFile = 'Test23Ymal')

    def test_vrf_26_Preconfiguration_dep_conf_TE1308(self):
        self.init()

        self.step.genStep("Create Template file in Orch.")
        preconfigdata = {
            "name": "Test1",
            "serialNum": '',
            "tag": "",
            "comment": "",
            "autoApply": False,
            "configData": self.configData
        }

        self.step.genStep(" Validate Template for given appliance")
        responce = self.validateTemplate(GmsRestURL.GMS_PRECONFIGURATION_VALIDATION, preconfigdata)

        self.step.genStep("Verify its a request with status code s 200")
        assert_equal(responce.status_code, 200)

        id = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, preconfigdata)
        time.sleep(10)
        self.preconfigId = id['id']
        time.sleep(10)

        self.step.genStep("Verify the Template Status is not finished ('False') before applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)[
            "completionstatus"]
        time.sleep(10)
        assert_false(complitionStatus)

        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = ''

        self.step.genStep("Fetch NEPK ID for appliance to which Template is applied")
        for appliance in self.appliances:
            if self.drive_data["hostName"][0] in appliance['hostName']:
                self.nepks = appliance['id']

        self.step.genStep("Apply Template created to appliance ecva")
        id = postGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfigId, self.nepks), {})
        time.sleep(30)

        self.step.genStep("Verify the Template Status is Finished after approving appliance and it is applied")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)[
            "completionstatus"]
        time.sleep(10)
        assert_true(complitionStatus)
    
        data = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % self.nepks)

        for i in data['modeIfs']:
            if (i['ifName'] == 'wan2') and (i['applianceIPs'][0]['vlan']=='50'):
                assert_true(True,"Test Case :1 -Pass vlan interfave wan2.50 with dhcp tagged is created ")
                break
        else:
            assert_false(True,"Test Case :1 -Fail vlan interfave wan2.50 with dhcp tagged is not created ")

        for i in data['modeIfs']:
            if (i['ifName'] == 'wan3') and not('vlan' in i['applianceIPs'][0]):
                assert_true(True,"Test Case :2 -Pass wan3 interfave with dhcp tagged is created ")
                break
        else:
            assert_false(True,"Test Case :2 -Fail wan3 interface dhcp tagged is not created ")

        for i in data['modeIfs']:
            if (i['ifName'] == 'wan4') and (i['applianceIPs'][0]['vlan']==100) and (i['applianceIPs'][0]['ip']==(lab_credentials.get('ip_3058'))):
                assert_true(True,"Test Case :3 -Pass  vlan interfave wan4.100 is created with dhcp tagged is created ")
                break
        else:
            assert_false(True,"Test Case :3 -Fail  vlan interfave wan4.100 is not created with dhcp tagged is created  ")


    def del_sub_interface(self,spa,iface,ip=('0.0.0.0'),vlan=None):
        '''
        :param spa:
        :param iface:
        :param ip:
        :param vlan:
        :return:
        '''
        self.step.genInfo("Delete sub interface")
        if vlan:
            vlan = int(vlan)
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        flag = False
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_ifaces["ifName"]:
                for sub_iface in dep_ifaces["applianceIPs"]:
                    if sub_iface['ip'] == ip and (sub_iface.get("vlan") == vlan or sub_iface.get("vlan") == str(vlan)):
                        #dep_ifaces["applianceIPs"].pop(dep_ifaces["applianceIPs"].index(sub_iface))
                        dep_data["modeIfs"].remove(dep_ifaces)
                        logging.info("Going to delete the iface %s subinterface %s ip and vlan %s" % (iface,ip, str(vlan)))
                        logging.info("Deployment data to post %s" % dep_data)
                        appliancePostBySp(RestURL.DEPLOYMENT, dep_data, spa)
                        flag = True
                        break
                else:
                    logging.warning("Unable to find the sub interface ip :%s and vlan %s" % (ip,str(vlan)))
        return flag


    def tearDown(self):
        try:
            self.step.genStep("Delete Interfaces created by preconfig file")
            self.del_sub_interface(self.sp1, 'wan3')
            self.del_sub_interface(self.sp1, 'wan4', ip=(lab_credentials.get('ip_3058')), vlan='100')
            self.del_sub_interface(self.sp1, 'wan2', vlan='50')
            self.step.genStep("Delete Preconfig file")
            deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)
            self.step.genInfo("Restore settings as part of Tear down process.")
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)