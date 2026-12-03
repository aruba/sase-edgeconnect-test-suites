import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.test_aa_shaper_setup
]
class TestShaperSetup(TestCase):
    """
    author: rbaranwal
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)

    def test_aa_shaper_setup(self):
        self.app_groups = ['Real-Time', 'Interactive', 'best-effort']
        self.apps = [['Ms_messenger', 'Citrix-ima'], ['Pcanywhere', '3par'], ['Cvs', 'Ftps']]
        self.gmsrest = GmsRest()
        self.resource_key = "?resourceKey=userdefined"

        self.existing_app_groups = getGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION % self.resource_key)
        self.new_app_groups = copy.deepcopy(self.existing_app_groups)
        for app_group in self.app_groups:
            if app_group not in self.existing_app_groups:
                self.new_app_groups[app_group] = {"apps":[""],"parentGroup":None}
        for i, apps in enumerate(self.apps):
            for app in apps:
                if not app in self.new_app_groups[self.app_groups[i]]['apps']:
                    self.new_app_groups[self.app_groups[i]]['apps'].append(app)
                for index in range(0, 3):
                    if index == i:
                        continue
                    if app in self.new_app_groups[self.app_groups[index]]['apps']:
                        self.new_app_groups[self.app_groups[index]]['apps'].remove(app)
        postGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION % self.resource_key, self.new_app_groups)





