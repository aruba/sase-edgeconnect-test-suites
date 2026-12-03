import lab_credentials
import pytest
import time
from ruamel.yaml import YAML

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_25_Preconfiguration_verification_deploymentInfoMod_TE832
]
class test_vrf_25_Preconfiguration_verification_deploymentInfoMod_TE832(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21199:TE-832 (Validating GMS-18373)
    Preconfiguration - Failures after upgrade to Orchestrator on applying Temp.file for Module
    deploymentInfo.
    author: Natasha
    """

    def init(self):
        self.step.genStep("Fetch Seg ID for RED segment")
        seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"
        self.DefsegId = int(seg.split('(')[1].replace(")", ""))

        self.step.genStep("Encode 'Test22Ymal' template file")
        if self.beyond954:
            self.step.genStep("adding serverPerSegment and  remove shapeInboundTraffic in yaml file for 9.5.4 template change")
            yaml = YAML()
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test22Ymal') as file:
                documents = yaml.load(file)
                if 'shapeInboundTraffic' in documents['deploymentInfo']:
                    del documents['deploymentInfo']['shapeInboundTraffic']
                documents['deploymentInfo']['serverPerSegment'] = False
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test22Ymal', 'w') as file:
                documents = yaml.dump(documents, file)
        self.step.genStep("Encode 'Test22Ymal' template file with natMode as invalid string")
        self.encodeConfigdata(tempFile='Test22Ymal')

        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = ''

        self.step.genStep("Fetch NEPK ID for appliance to which Template is applied")
        for appliance in self.appliances:
            if self.drive_data["hostName"][0] in appliance['hostName']:
                self.nepks = appliance['id']

    def test_vrf_25_Preconfiguration_verification_deploymentInfoMod_TE832(self):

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

        self.step.genStep(" Validate Template for given appliance")
        responce = self.validateTemplate(GmsRestURL.GMS_PRECONFIGURATION_VALIDATION,preconfigdata)

        self.step.genStep("Verify its a request with status code s 200")
        assert_equal(responce.status_code,200)

        id = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, preconfigdata)

        time.sleep(30)
        self.preconfigId = id['id']

        self.step.genStep("Verify the Template Status is not finished ('False') before applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_false(complitionStatus)

        self.step.genStep("Apply Template created to appliance ecva")
        id = postGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfigId, self.nepks), {})
        time.sleep(30)

        self.step.genStep("Verify the Template Satus is Finished after approving appliance and it is applied")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        assert_true(complitionStatus)

        self.step.genStep("Verify the deployment data on Applinace A")
        data = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % self.nepks)

        wan0Ip = (lab_credentials.get('ip_1764'))
        wan0Mask = 24
        self.step.genStep("Verify Segment/IP/Label for lan0 and lan1 interfcae applied via Template")
        for i in data['modeIfs']:
            if i['ifName'] == 'wan0':
                wan0Ip = i['applianceIPs'][0]['ip']
                wan0Mask = i['applianceIPs'][0]['mask']
        assert_equal(wan0Ip , ('0.0.0.0'))
        assert_equal(wan0Mask, 0)

        self.step.genStep("Delete Preconfig file")
        deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)

        self.after()

    def after(self):
        if self.beyond954:
            self.step.genStep("adding serverPerSegment and  remove shapeInboundTraffic in yaml file for 9.5.4 template change")
            yaml = YAML()
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test22OrignalYmal') as file:
                documents = yaml.load(file)
                if 'shapeInboundTraffic' in documents['deploymentInfo']:
                    del documents['deploymentInfo']['shapeInboundTraffic']
                documents['deploymentInfo']['serverPerSegment'] = False
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test22OrignalYmal', 'w') as file:
                documents = yaml.dump(documents, file)
        self.step.genStep("Encode 'Test22Ymal' template file with natMode as invalid string")
        self.encodeConfigdata(tempFile = 'Test22OrignalYmal')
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

        self.step.genStep(" Validate Template for given appliance")
        responce = self.validateTemplate(GmsRestURL.GMS_PRECONFIGURATION_VALIDATION,preconfigdata)

        self.step.genStep("Verify its a request with status code s 200")
        assert_equal(responce.status_code,200)

        id = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, preconfigdata)

        time.sleep(30)
        self.preconfigId = id['id']

        self.step.genStep("Verify the Template Status is not finished ('False') before applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_false(complitionStatus)

        self.step.genStep("Apply Template created to appliance ecva")
        id = postGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfigId, self.nepks), {})
        time.sleep(30)

        self.step.genStep("Verify the Template Status is  finished ('True') after applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        assert_true(complitionStatus)

        self.step.genStep("Verify the deployment data on Applinace A")
        data = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % self.nepks)

        wan0Ip = ('0.0.0.0')
        wan0Mask = 0
        self.step.genStep("Verify Segment/IP/Label for lan0 and lan1 interfcae applied via Template")
        for i in data['modeIfs']:
            if i['ifName'] == 'wan0':
                wan0Ip = i['applianceIPs'][0]['ip']
                wan0Mask = i['applianceIPs'][0]['mask']
        assert_equal(wan0Ip , (lab_credentials.get('ip_1764')))
        assert_equal(wan0Mask, 24)

        self.step.genStep("Delete Preconfig file")
        deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)

