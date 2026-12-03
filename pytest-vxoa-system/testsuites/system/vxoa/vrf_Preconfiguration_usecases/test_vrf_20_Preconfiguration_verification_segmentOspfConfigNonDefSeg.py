import pytest
import sys
import time


from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_20_Preconfiguration_verification_segmentOspfConfigNonDefSeg
]
class testvrf20PreconfigurationverificationsegmentOspfConfigNonDefSeg(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21196:Pre-configuration Feature for VRF
    GMS-19634:
    segmentOspfConfig Non-Default Seg
    author: Natasha
    """


    def init(self):

        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Red"], zones=["Default"])

        self.step.genStep("Encode 'Test19Ymal' template file with Identifier Value as blank")
        self.encodeConfigdata(tempFile = 'Test19Ymal')

    def test_vrf_20_Preconfiguration_verification_segmentOspfConfigNonDefSeg(self):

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

        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = ''

        self.step.genStep("Fetch NEPK ID for appliance to which Template is applied")
        for appliance in self.appliances:
            if self.drive_data["hostName"][0] in appliance['hostName']:
                self.nepks = appliance['id']

        self.step.genStep("Apply Template created to appliance ecva")
        id = postGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfigId, self.nepks), {})
        time.sleep(60)

        self.step.genStep("Verify the Template Status is finished ('True') after applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_true(complitionStatus)

        self.step.genStep("Fetch Seg ID for RED segment")
        seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"
        self.segId = int(seg.split('(')[1].replace(")", ""))

        self.step.genStep("Validate OSPF")
        intf1=self.drive_data['intf'][1]
        rest_dt = applianceGet('ospf/config/vrfs/%s/interfaces' % self.segId)
        assert_equal(list(rest_dt.keys()),[self.drive_data['intf'][1]])
        assert_equal(rest_dt[intf1]['area'],self.drive_data['area_id'][1])
        assert_equal(rest_dt[intf1]['comment'], 'ospf interface config with standard area type')

        ospf_config = applianceGetByIndex('ospf/config/vrfs/%s/system' %self.segId, 'a')

        assert_equal(self.drive_data['bgpRtrId'][0], ospf_config['routerId'])
        assert_equal(True, ospf_config['enable'])

        self.step.genStep("Disable OSPF")
        appliancePostByIndex('ospf/config/vrfs/%s/interfaces' % self.segId, {}, 'a')
        appliancePostByIndex('ospf/config/areas', {self.segId:{}}, 'a')

        self.org_ospf_config = copy.copy(ospf_config)
        ospf_config['enable'] = 'false'
        appliancePostByIndex('ospf/config/vrfs/%s/system' %self.segId, ospf_config,'a')

        self.step.genStep("Delete Preconfig")
        deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Default"], zones=["Default"])
