import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgshaper,
    pytest.mark.test_template_groups_shaper_validation
]
class TestTemplateGroupsShaperValidation(unittest.TestCase):
    """
    sel-881: Verify 'Priority', 'Min Bandwidth %', 'Max Bandwidth %', 'Excess Weighting' and 'Max Wait Time (ms)' Validations -- Shaper
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_templateGroupsShaperValidation(self):
        temp = self.tg.el["link tn_shaper"]
        self.step.genStep("Switch to '%s' template" % temp)
        self.tg.switchTemplate(temp)
        el = self.tg.be.el['gms_templates_shaper']
        sec_in = self.tg.be.icon(attr=el['icon cmn_block'], num=1).xpath
        sec_out = self.tg.be.icon(attr=el['icon cmn_block'], num=2).xpath
        
        neg_values = [[el['table priority'],negValue("number", [1,10])],
                      [el['table min_bw'],negValue("number", [0,100])],
                      [el['table excess_weight'],negValue("number", [1,10000])],
                      [el['table max_bw'],negValue("number", [0,100])],
                      [el['table wait_time'],negValue("number", [1,1000000])],
                      [el['table rate_limit'],negValue("number", [0,4000000000])]]
        btn_inbd = self.tg.be.button(ui_name=el['button def_inbound'])
        btn_outbd = self.tg.be.button(ui_name=el['button def_outbound'])
        btn_inbd.click(1)
        self.tg.be.button(ui_name=el['button def_add_shaper'], section=sec_in).click(0.5)
        for btn in [btn_inbd, btn_outbd]:
            btn.click(1)
            self.tg.tb = self.tg.tb(index=el['table id'],table=self.tg.be.icon(attr=el['icon mod_select'], ignore_hidden=True).xpath)
            orig_table = self.tg.tb.data(columns=[el['table priority'],el['table min_bw'],el['table excess_weight'],el['table max_bw'],el['table wait_time'],el['table rate_limit']])
            self.tg.tb.select(row=1)
            for num,col in enumerate(neg_values):
                self.step.genStep("Input an invalid value in '%s'." % col[0])
                for neg_val in col[1]:
                    self.tg.tb.set(value={col[0]:neg_val})
                    time.sleep(0.5)
                    self.step.genStep("Verify error message for this value is given.")
                    assert_true(self.tg.be.icon(attr=self.tg.be.el['common_element']['icon global_msg'],comment='Global Error Message').is_displayed())
                self.tg.tb.set(value={col[0]:orig_table[0][num]})
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
