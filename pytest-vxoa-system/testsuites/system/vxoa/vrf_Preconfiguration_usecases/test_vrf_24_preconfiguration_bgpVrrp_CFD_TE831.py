import lab_credentials
import pytest
import time


from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_24_preconfiguration_bgpVrrp_CFD_TE831
]
class test_vrf_24_preconfiguration_bgpVrrp_CFD_TE831(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21198:TE-831-Preconfig failing for Lowes -- BGP and VRRP modules failing
    bgpSystemConfig and vrrp:
    author: Natasha
    """


    def init(self):
        self.step.genStep("Encode 'Test11Ymal' template file with Identifier Value as blank")
        self.encodeConfigdata(tempFile = 'Test21Ymal')

        self.step.genStep("Deleting existing BGP and VRRP")
        self.deleteVRRP()
        self.deleteBGPConfig()

        self.step.genInfo("Expected VRRP Config")
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '1': {
                    "group_id": 1,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1768')),
                    "adv_timer": 1,
                    "priority": 128,
                    "preempt": True,
                    "auth": "",
                    "desc": "vrrp 1"
                }
            }
        }

    def test_vrf_24_preconfiguration_bgpVrrp_CFD_TE831(self):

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
        time.sleep(30)

        self.step.genStep("Verify the Template Status is not finished ('False') before applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_true(complitionStatus)

        self.verifyBGPConfigByRest()

        self.deleteBGPConfig()

        self.step.genInfo("Validate VRRP Config")
        self.verifyVRRPConfigByRest(exp_cfg=self.vrrp_cfg)

        self.deleteVRRP()

        self.step.genStep("Delete preconfig Template")
        deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)


    def verifyVRRPConfigByRest(self, exp_cfg={}):
        self.sp_names = ['autovrf3-ecva']
        self.step.genStep("Expected VRRP configuration as below:")
        self.step.genInfo(exp_cfg)
        for sp, name in enumerate(self.sp_names):
            self.step.genStep("Verify VRRP configuration on appliance %s by REST API" % name)
            vrrp_rest = applianceGetBySp(RestURL.VRRP, self.sp1)
            for key in exp_cfg[str(sp)]:
                exp_vrrp = exp_cfg[str(sp)][str(key)]
                for num, act_vrrp in enumerate(vrrp_rest):
                    if int(act_vrrp['groupId']) == int(key):
                        assert_equal(str(act_vrrp['interface']), str(exp_vrrp['interface']))
                        assert_equal(str(act_vrrp['enable']).lower(), str(exp_vrrp['enable']).lower())
                        assert_equal(str(act_vrrp['vipaddr']), str(exp_vrrp['vipaddr']))
                        assert_equal(str(act_vrrp['adv_timer']), str(exp_vrrp['adv_timer']))
                        assert_equal(str(act_vrrp['priority']), str(exp_vrrp['priority']))
                        assert_equal(str(act_vrrp['preempt']),  str(exp_vrrp['preempt']))
                        assert_equal(str(act_vrrp['auth']), str(exp_vrrp['auth']))
                        assert_equal(str(act_vrrp['desc']), str(exp_vrrp['desc']))

    def deleteVRRP(self):
        self.step.genStep('Delete all existing VRRP configuration on autovrf3-ecva.')
        output = self.spsessions[0].execute('show vrrp brief')
        lines = output.split("\r\n")
        lines_count = len(lines)
        for j in range(lines_count):
            row = lines[j].strip().split()
            if row[0] != "show" and row[0] != "Intf" and row[0] != "%":
                self.spsessions[0].execute('no interface %s vrrp %s' % (row[0], row[1]))


    def verifyBGPConfigByRest(self):
        self.step.genStep("Validate BGP in appliance")
        preconfigBGP = self.GetBGP(self.sp1,'Default')
        assert_equal(preconfigBGP["rtr_id"],self.drive_data["bgpRtrId"][1])
        assert_true(preconfigBGP["enable"])

        BGPneighborCount = 0
        for neighbor in preconfigBGP['neighbor']:
            if preconfigBGP['neighbor'][neighbor]['self'] == self.drive_data["bgpNeighbor"][2] and preconfigBGP['neighbor'][neighbor]['lcl_interface']== self.drive_data["interface"][0] :
                BGPneighborCount= BGPneighborCount+1
        assert_equal(BGPneighborCount, 1)


    def deleteBGPConfig(self):
        self.step.genStep("Delete BGP in appliance and Disable BGP")
        assert_true(self.DeleteBGPNeighbor(self.sp1,self.drive_data["bgpNeighbor"][0]))

        preconfigBGP = self.GetBGP(self.sp1,'Default')
        preconfigBGP["enable"] = False
        appliancePostBySp('bgp/config/system', preconfigBGP, self.sp1)
