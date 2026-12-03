import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.TestQosPolicyMonitorUser,
    pytest.mark.monitoruser
]
class TestQosPolicyMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not apply any changes to Qos Policy page
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
            
    def test_qosPolicyMonitorUser(self):
        qos = QoS()
        qosel = dict(list(qos.be.el['vxoa_conf_qos'].items()) + list(qos.ens.items()))
        self.step.genStep('Verify the elements are displayed in the page correctly')
        for key,val in list(qos.be.dict_filter(qosel, ['text title', 'button add_map', 'button del_map', 
        'button rename_map', 'button add_rule', 'checkbox active_map', 'select select_map', 'inputbox search',
        'link access_lists', 'link route_policy', 'link opt_policy']).items()):
            assert_true(qos.be.auto_detect(element_type=key, ui_name=val, section=qos.be.icon(attr=qosel['icon el_section']).xpath).is_displayed())
        assert_false(qos.be.button(ui_name=qosel['button apply']).is_enabled())
        assert_false(qos.be.icon(attr=qosel['icon cancel']).is_enabled())
        
        self.step.genStep('Get current configuration')
        cur_map = qos.be.select(comment='QoS Map').value
        cur_rules = qos.tb.data()
        
        self.step.genStep('Add a QoS map and a rule')
        qos.be.button(ui_name=qosel['button add_map']).click(1)
        name = genRandomChar('alphabet', 8)
        qos.be.inputbox(ui_name=qosel['inputbox map_name'], section=qosel['section create_map']).set(name)
        qos.be.button(ui_name=qosel['button add'], section=qosel['section create_map']).click(2)
        qos.be.button(ui_name=qosel['button add_rule']).click()
        qos.tb.set(value={qosel['table hdr_prio']:random.randint(1,65534)})
        
        self.step.genStep('Apply the changes')
        qos.be.button(ui_name=qosel['button apply']).click(2)
        
        self.step.genStep('Verify "%s" is dispalyed' % qosel['text no_permission'])
        assert_true(qos.be.text(ui_name=qosel['text no_permission']).is_displayed())
        
        self.step.genStep('Click Cancel button')
        qos.be.icon(attr=qosel['icon cancel']).click(2)
        
        self.step.genStep('Verify the configuration is restored')
        assert_true(name not in qos.be.select(comment='QoS Map').options)
        assert_equal(cur_map, qos.be.select(comment='QoS Map').value)
        assert_equal(cur_rules, qos.tb.data())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
