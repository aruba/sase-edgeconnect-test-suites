import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.test_zz_subnet_share_routemap_suite_teardown
]
class TestZzSubnetShareRouteMapSuiteTeardown(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-58550: Testcase to cleanup environment after Route map enhancement Feature Test. 
	            Delete Red segment, remove OSPF and BGP configuration on appliances and remove bio
    author: gboga
    """
    def init(self):

        self.vrs_names = self.drive_data['vrnames']
        self.vrs = createSpecificVRInfo(self.vrs_names)

    def test_zz_subnet_share_routemap_suite_teardown(self):

        self.init()
        self.step.genStep('Remove OSPF and BGP configuration on appliance A in default segment')
        self.disableOspf(self.sps[0], self.default_segment)
        self.disableBgp(self.sps[0], self.default_segment)

        self.step.genStep('Remove OSPF and BGP configuration on appliance B in red segment')
        self.disableOspf(self.sps[1], self.red_segment)
        self.disableBgp(self.sps[1], self.red_segment)

        self.step.genStep('Remove OSPF and BGP configuration VRs')
        self.removeOspfBGPOnVRs([self.vrs[0], self.vrs[2]], rm_type='bgp')
        self.removeOspfBGPOnVRs([self.vrs[4], self.vrs[5]], rm_type='ospf')

        self.step.genStep('Delete segments and BIO')
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def tearDown(self):
        self.step.genInfo("teardown")
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)