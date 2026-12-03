import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.FIPS_Regression_FIPS2,
    pytest.mark.FIPS_Regression_VRF_FIPS2,
    pytest.mark.test_avc_app_name_zerto_mgmt_FIPS2
]
class TestAVCAppNameZertoMgmtFIPS2(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4099:Verify Built-in applications:zerto_mgmt
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_zerto_mgmt'][0]
        self.ports = self.drive_data['name_zerto_mgmt'][2]
        self.skip_errors = True

    def del_acl(self):
        self.step.genInfo("Fetching Acl's")
        url="acls/"
        #self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        output1 = applianceGetBySp(url,self.sps[0])
        output2 = applianceGetBySp(url,self.sps[1])
        self.step.genInfo(output1)
        self.step.genInfo(output2)
        if len(output1)>=1:
            for key,val in list(output1.items()):
                tail_url=url+key
                self.step.genInfo("deleting acl : "+key)
                applianceRestDeleteBySp(tail_url, self.sps[0])
                time.sleep(10)
        if len(output2)>=1:
            for key,val in list(output1.items()):
                tail_url=url+key
                self.step.genInfo("deleting acl : " + key)
                applianceRestDeleteBySp(tail_url, self.sps[1])
                time.sleep(10)

    def test_avc_app_name_zerto_mgmt_FIPS2(self):
        self.systemVxoaOverlaysAVC()

    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            time.sleep(60)
            self.step.genStep('Delete ACL policy on both appliance')
            self.del_acl()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)