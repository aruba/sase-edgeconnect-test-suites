import lab_credentials
import pytest
import sys
import time
from ruamel.yaml import YAML

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_02_Preconfiguration_verification
]
class Testvrf02Preconfigurationverification(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    VXOA-57929:Pre-configuration Feature for VRF
    Create a template >>Apply to Applinace >> Validate Template is
    author: Natasha
    """

    def init(self):
        self.step.genStep("Fetch Seg ID for RED segment")
        seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"
        self.DefsegId = int(seg.split('(')[1].replace(")", ""))

        self.step.genStep("Fetch Seg ID for RED segment")
        seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"
        self.segId = int(seg.split('(')[1].replace(")", ""))

        if self.beyond954:
            self.step.genStep("adding ikePrf and  ipsecSuiteB in yaml file for 9.5.4 template change")
            yaml = YAML()
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test1Ymal') as file:
                documents = yaml.load(file)
                if 'shapeInboundTraffic' in documents['deploymentInfo']:
                    del documents['deploymentInfo']['shapeInboundTraffic']
                if self.beyond960:
                    documents['segmentLocalRoutes'][0]['routes'][0].update({'routeLabel': 'Internet'})
                documents['deploymentInfo']['serverPerSegment'] = False
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test1Ymal', 'w') as file:
                documents = yaml.dump(documents, file)
        self.step.genStep("Encode 'Test1Ymal' template file with natMode as invalid string")
        self.encodeConfigdata(tempFile='Test1Ymal')


    def test_vrf_02_Preconfiguration_verification(self):

        self.init()

        self.step.genStep("Create Template file in Orch.")
        f = open('testsuites/system/vxoa/vrf_Preconfiguration_usecases/output.yaml','r')
        self.configData = f.read().split(',')[1]
        preconfigdata = {
            "name": "Test1",
            "serialNum": self.drive_data["serialno"][0],
            "tag": "",
            "comment": "",
            "autoApply": False,
            "configData": self.configData
        }
        id = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, preconfigdata)
        time.sleep(10)
        self.preconfigId = id['id']
        time.sleep(10)

        self.step.genStep("Verify the Template Status is not finished ('False') before applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_false(complitionStatus)

        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = ''

        self.step.genStep("Fetch NEPK ID for appliance to which Template is applied")
        for appliance in self.appliances:
            if self.drive_data["hostName"][0] in appliance['hostName']:
                self.nepks = appliance['id']


        self.step.genStep("Verify the deployment data on Appliance A before appyling template")
        data = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % self.nepks)

        interfaceSeglan0 = False
        interfaceSeglan1 = False

        self.step.genStep("Verify Segment for lan0 and lan1 interface before applying Template")
        for i in data['modeIfs']:
            if i['ifName'] == 'lan0':
                if i['applianceIPs'][0]['vrf'] == self.DefsegId:
                    interfaceSeglan0 = True
                self.step.genStep("Verify segment for lan0 as Default")
                assert_true(interfaceSeglan0)

            if i['ifName'] == 'lan1':
                if i['applianceIPs'][0]['vrf'] == self.DefsegId:
                    interfaceSeglan1 = True
                self.step.genStep("Verify segment for lan1 as Default")
                assert_true(interfaceSeglan1)

        self.step.genStep("Verify static route is not present before applying Template")
        routes = getGmsRestSession(GmsRestURL.SUBNETS_FALSE % self.nepks)
        subnetPresent = False
        if str(self.segId) in routes['subnets']:
            for rtr in routes['subnets'][str(self.segId)]['entries']:
                if rtr['state']['prefix']==self.drive_data["StaticRoute"][0] and  rtr['state']['ifName']=='lan0':
                    self.step.genStep("static route is present before applying Template")
                    subnetPresent = True
                    break
        assert_false(subnetPresent)

        self.step.genStep("Apply Template created to appliance ecva")
        id = postGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfigId, self.nepks), {})
        time.sleep(30)
        self.step.genStep("Verify the Template Status is Finished after approving appliance and it is applied")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_true(complitionStatus)

        self.step.genStep("Verify the deployment data on Applinace A")
        data = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % self.nepks)

        interfaceSeglan0 = False
        interfaceSeglan1 = False
        lan0Ip = False
        lan0Lable = False
        lan1Ip = False
        lan1Lable = False

        self.step.genStep("Verify Segment/IP/Lable for lan0 and lan1 interfcae applied via Template")
        for i in data['modeIfs']:
            if i['ifName'] == 'lan0':
                if i['applianceIPs'][0]['vrf'] == self.segId:
                    interfaceSeglan0 = True
                    if  i['applianceIPs'][0]['ip'] == self.drive_data["lan0IpMask"][0] and i['applianceIPs'][0]['label'] == self.lan_labels['Voice']:
                        lan0Ip = True
                        lan0Lable = True
                self.step.genStep("Verify segment for lan0 as Red, lan0Ip and Lan0label")
                assert_true(interfaceSeglan0)
                assert_true(lan0Ip)
                assert_true(lan0Lable)

            if i['ifName'] == 'lan1':
                if i['applianceIPs'][0]['vrf'] == 0:
                    interfaceSeglan1 = True
                    if  i['applianceIPs'][0]['ip'] == self.drive_data["lan1IpMask"][0] and i['applianceIPs'][0]['label'] == self.lan_labels['Data']:
                        lan1Ip = True
                        lan1Lable = True
                self.step.genStep("Verify segment for lan1 as Default, lan1Ip and Lan1label")
                assert_true(interfaceSeglan1)
                assert_true(lan1Ip)
                assert_true(lan1Lable)


        self.step.genStep("Verify static route added and subnet sharing enabled via Template")
        routes = applianceGetBySp("subnets3/all/vrfs/%s" % self.segId, self.sps[0])
        subnetPresent = False
        for rtr in routes['subnets']['entries']:
            if rtr['state']['prefix'] == self.drive_data["StaticRoute"][0] and rtr['state']['ifName'] == 'lan0' and \
                    rtr['state']['nextHop'] == (lab_credentials.get('ip_3035')):
                subnetPresent = True
                break
        assert_true(subnetPresent)

        self.verifySubnetSharing()

        self.step.genStep("Delete Preconfig file")
        deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)

        self.step.genStep("Update Lan0 interface in deployment page to default segment")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][2]], vrfs=["Default"], zones=["Default"])

        self.step.genStep("Delete static route and disable subnet sharing for segment")
        self.spsessions[0].execute(
            "no subnet %s segment Red nexthop %s interface lan0" % (self.drive_data["StaticRoute"][0], (lab_credentials.get('ip_3035'))))
        self.modify_subnet_sharing(self.sp1, vrf_id_list=[self.segId], lan_subnet_advertise=False,
                                   wan_subnet_advertise=False)


