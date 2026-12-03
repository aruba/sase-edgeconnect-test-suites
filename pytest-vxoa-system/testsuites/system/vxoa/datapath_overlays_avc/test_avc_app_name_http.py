import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_http
]
class TestAVCAppNameHttp(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3967:Verify Built-in applications:http
    author: jiel
    """
    def init(self):
        sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        self.step.genInfo('Get spa version: %s' % sp_version)

        if compareApplianceVersion(self.spsessions[0],"8.1.7") or sp_version<=815:
            self.app_name = self.drive_data['name_http'][0]
        else:
            self.app_name = 'apache-tomcat'
        self.ports = self.drive_data['name_http'][2]

    def test_AVCAppNameHttp(self):
        self.systemVxoaOverlaysAVC()
