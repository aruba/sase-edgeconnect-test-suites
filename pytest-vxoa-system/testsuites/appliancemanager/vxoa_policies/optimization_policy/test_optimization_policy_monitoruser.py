import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptimizationPolicyMonitorUser,
    pytest.mark.monitoruser
]
class TestOptimizationPolicyMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not apply any changes to Optimization Policy page
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
            
    def test_optimizationPolicyMonitorUser(self):
        opt = Optimization()
        
        el = dict(list(opt.be.el['vxoa_conf_opt'].items()) + list(opt.ens.items()))
        self.step.genStep('Verify the elements are displayed in the page correctly')
        for key,val in list(opt.be.dict_filter(el, ['text title', 'button add_map', 'button del_map', 
        'button rename_map', 'button add_rule', 'checkbox active_map', 'select select_map', 'inputbox search',
        'link access_lists', 'link route_policy', 'link qos_policy']).items()):
            assert_true(opt.be.auto_detect(element_type=key, ui_name=val, section=opt.be.icon(attr=el['icon el_section']).xpath).is_displayed())
        assert_false(opt.be.button(ui_name=el['button apply']).is_enabled())
        assert_false(opt.be.icon(attr=el['icon cancel']).is_enabled())
        
        self.step.genStep('Get current configuration')
        cur_map = opt.be.select(comment='Opt Map').value
        cur_rules = opt.tb.data()
        
        self.step.genStep('Add an Opt map and a rule')
        opt.be.button(ui_name=el['button add_map']).click(1)
        name = genRandomChar('alphabet', 8)
        opt.be.inputbox(ui_name=el['inputbox map_name'], section=el['section create_map']).set(name)
        opt.be.button(ui_name=el['button add'], section=el['section create_map']).click(2)
        opt.be.button(ui_name=el['button add_rule']).click()
        opt.tb.set(value={el['table hdr_prio']:random.randint(1,65534)})
        
        self.step.genStep('Apply the changes')
        opt.be.button(ui_name=el['button apply']).click(2)
        
        self.step.genStep('Verify "%s" is dispalyed' % el['text no_permission'])
        assert_true(opt.be.text(ui_name=el['text no_permission']).is_displayed())
        
        self.step.genStep('Click Cancel button')
        opt.be.icon(attr=el['icon cancel']).click(2)
        
        self.step.genStep('Verify the configuration is restored')
        assert_true(name not in opt.be.select(comment='Opt Map').options)
        assert_equal(cur_map, opt.be.select(comment='Opt Map').value)
        assert_equal(cur_rules, opt.tb.data())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
