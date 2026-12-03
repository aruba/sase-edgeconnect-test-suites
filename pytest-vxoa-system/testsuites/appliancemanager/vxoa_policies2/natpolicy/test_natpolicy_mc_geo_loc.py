import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_mc_geo_loc
]
class TestNATPolicyMcGeoLoc(VxoaPolicyMcSdTemp, unittest.TestCase):
    """
    sel-1255:Verify all operation about "Geo Location" in window "Match Criteria" works well.
    author: yizhang
    """
    def init(self):
        self.page = Nat()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox geo_loc']
        self.els = dict(list(self.page.el.items()) + list(self.page.ens.items()))
        self.val_msg = self.els['text val_msg_geo']
        self.rest_all_values = self.drive_data['def_geo_loc_vals']
        self.filter_str = ['unit', 'Taiwan']
        
    def before(self):
        self.step.genStep('Click icon of "Advanced Settings".')
        ctn_sec = self.page.be.icon(attr=self.els['icon ctn_sec']).xpath
        self.page.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click(1)
        
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def genRandomInputValue(self):
        self.random_value = random.choice([genRandomChar('alphabet', 8) + '*', '*' + genRandomChar('alphabet', 8)])
    
    def getRestMc(self):
        rest_data = self.page.getMapsDataFromRest()['map1']
        self.rest_mc = rest_data[0][1]
    
    def test_natpolicy_mc_geo_loc(self):
        self.vxoaPolicyMcSdTemp()
