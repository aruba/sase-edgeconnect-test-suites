import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.VRF_PassThroughTunnels,
    pytest.mark.test_18_zz_vrf_pt_teardown
]
class Test18zzvrfptteardown(SystemVrfPassThroughTunnelTemp, TestCase):
    """
    VXOA-57572-
    Clear configurations done for vrf sanity use cases.
    author: Natasha
    """

    def test_18_zz_vrf_pt_teardown(self):
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepk1 = ''
        self.nepk2 = ''
        for appliance in self.appliances:
            if 'ECVA' in appliance['hostName']:
                self.nepk1 = appliance['id']
            elif 'ECVB' in appliance['hostName']:
                self.nepk2 = appliance['id']

        self.deleteHAgroup(ha_interface='lan1')

        self.step.genStep("delete vrrp on ecva,ecvb")
        appliancePostBySp("vrrp", data=[], sp=self.sps[0])
        appliancePostBySp("vrrp", data=[], sp=self.sps[1])

        self.delete_segments()

        self.gmsrest.removeApplyOverlay()

    def deleteHAgroup(self, ha_interface='lan1'):

        self.step.genStep("Deleting HA group")
        HAdetail = {}
        app1_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk1))
        app2_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk2))
        self.old_app1_deployment = copy.deepcopy(app1_deployment)
        self.old_app2_deployment = copy.deepcopy(app2_deployment)
        index1 = []
        for ind, interface in enumerate(app1_deployment["modeIfs"]):
            if interface['ifName'] == ha_interface:
                index1.append(ind)
        [self.old_app1_deployment['modeIfs'].pop(x) for x in index1[::-1]]
        index2 = []
        for ind, interface in enumerate(app2_deployment["modeIfs"]):
            if interface['ifName'] == ha_interface:
                index2.append(ind)
        [self.old_app2_deployment['modeIfs'].pop(x) for x in index2[::-1]]
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk1), self.old_app1_deployment)
        time.sleep(60)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk2), self.old_app2_deployment)
        time.sleep(60)
        postGmsRestSession(GmsRestURL.HAGROUPS, HAdetail)
        self.step.genInfo("HA group deleted")
