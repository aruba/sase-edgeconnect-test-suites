import pytest
import sys
import time


from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_15_Preconfiguration_verification_ospfSystemConfig
]
class Testvrf15PreconfigurationverificationospfSystemConfig(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21191:Pre-configuration Feature for VRF
    ospfSystemConfig:
    author: Natasha
    """


    def init(self):
        self.step.genStep("Encode 'Test14Ymal' template file with Identifier Value as blank")
        self.encodeConfigdata(tempFile = 'Test14Ymal')

    def test_vrf_15_Preconfiguration_verification_ospfSystemConfig(self):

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
        seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"
        self.segId = int(seg.split('(')[1].replace(")", ""))

        self.step.genStep("Validate OSPF Preconfig")
        intf0=self.drive_data['intf'][0]
        intf1=self.drive_data['intf'][1]
        rest_dt = applianceGet('ospf/config/vrfs/%s/interfaces' % self.segId)
        time.sleep(30)
        assert_equal(list(rest_dt.keys()),[self.drive_data['intf'][1]])
        assert_equal(rest_dt[intf1]['area'],self.drive_data['area_id'][1])
        assert_equal(rest_dt[intf1]['comment'], 'ospf config 1')


        ospf_config = applianceGetByIndex('ospf/config/vrfs/%s/system' %self.segId, 'a')

        assert_equal(self.drive_data['bgpRtrId'][0], ospf_config['routerId'])
        assert_equal(True, ospf_config['enable'])


    def tearDown(self):
        try:
            self.disableOspf(self.sp1)
            deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)

            self.step.genInfo("Restore settings as part of Tear down process.")
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


    def disableOspf(self, sp, segment='Default', del_areas_intf=True):
        if del_areas_intf:
            self.deleteOspfInterface(sp, segment)
            self.deleteAreas(sp, segment)
        segment_id = self.get_segment_id(segment)
        self.step.genStep('Disable OSPF on the %s segment on the appliance %s.' % (segment, sp['name']))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, sp)
        rest_data['enable'] = False
        if 'routerId' not in list(rest_data.keys()):
            rest_data['routerId'] = '0.0.0.0'
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, sp)

    def deleteOspfInterface(self, sp, segment='Default', interfaces=[]):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        if not rest_data:
            self.step.genInfo('No interfaces present.')
            return
        if interfaces:
            self.step.genStep('Deleting the OSPF interfaces "%s" on the %s segment on the appliance %s.' % (interfaces, segment, sp['name']))
            for interface in interfaces:
                rest_data.pop(interface, None)
        else:
            self.step.genStep('Deleting all the OSPF interfaces on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data = {}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)

    def deleteAreas(self, sp, segment='Default', areas=[]):
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, sp)
        if not rest_data[segment_id]:
            self.step.genInfo('No areas present.')
            return
        if areas:
            self.step.genStep('Deleting the areas "%s" on the %s segment on the appliance %s.' % (areas, segment, sp['name']))
            for area in areas:
                rest_data[segment_id].pop(area, None)
        else:
            self.step.genStep('Deleting all the Areas on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data[segment_id] = {}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, sp)