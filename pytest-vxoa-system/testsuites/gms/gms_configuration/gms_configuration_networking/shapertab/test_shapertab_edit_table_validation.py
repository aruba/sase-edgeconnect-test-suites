import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_edit_table_validation
]
class TestShaperTabEditTableValidation(unittest.TestCase):
    """
    Verify the validations for the fields in shaper table for both inbound and outbound.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.tree.select(self.appliance_1)
        self.menu = Menu()
        self.report = ShaperTab()
        self.common_el = self.report.be.el['common_element']
        self.report.vel=self.report.be.el['vxoa_conf_shaper']
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_ShaperTabEditTableValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=20)
        self.report.vtb = self.report.tb(table=self.edit_section)
        
        el = self.report.vel
        self.step.genStep('Add a new shaper for inbound.')
        btn_inbd = self.report.be.button(ui_name=el['button def_inbound'],section=self.edit_section)
        btn_outbd = self.report.be.button(ui_name=el['button def_outbound'],section=self.edit_section)
        btn_inbd.click(0.5)
        self.report.be.button(ui_name=el['button def_add_shaper'],section=self.edit_section).click(0.5)
        
        self.step.genStep('Generate test data of negitive validation test for column "%s".' % el['table hdr_pri'])
        inval_dt = {}
        inval_pri = [[genRandomChar(length=1), el['text err_pri_msg1']]]
        inval_pri.append([random.choice(self.drive_data['pri_range'])])
        inval_pri.append(['\ue007', el['text err_pri_msg1']])
        inval_pri.append([str(random.choice([int(self.drive_data['pri_range'][0])-1, int(self.drive_data['pri_range'][1])+1]))+'\ue007', el['text err_pri_msg2']])
        inval_pri.append([random.choice(self.drive_data['pri_range'])])
        inval_dt[el['table hdr_pri']] = inval_pri
        
        self.step.genStep('Generate test data of negitive validation test for column "%s".' % el['table hdr_min_mb'])
        inval_minbw = [[genRandomChar(length=1), el['text err_minbw_msg1']]]
        inval_minbw.append([random.choice(self.drive_data['minbw_range'])])
        inval_minbw.append(['\ue007', el['text err_minbw_msg1']])
        inval_minbw.append([str(int(self.drive_data['minbw_range'][1])+1)+'\ue007', el['text err_minbw_msg2']])
        inval_minbw.append([random.choice(self.drive_data['minbw_range'])])
        inval_dt[el['table hdr_min_mb']] = inval_minbw
        
        self.step.genStep('Generate test data of negitive validation test for column "%s".' % el['table hdr_ew'])
        inval_ew = [[genRandomChar(length=1), el['text err_ew_msg1']]]
        inval_ew.append([random.choice(self.drive_data['ew_range'])])
        inval_ew.append(['\ue007', el['text err_ew_msg1']])
        inval_ew.append([str(random.choice([int(self.drive_data['ew_range'][0])-1, int(self.drive_data['ew_range'][1])+1]))+'\ue007', el['text err_ew_msg2']])
        inval_ew.append([random.choice(self.drive_data['ew_range'])])
        inval_dt[el['table hdr_ew']] = inval_ew
        
        self.step.genStep('Generate test data of negitive validation test for column "%s".' % el['table hdr_max_mb'])
        inval_maxbw = [[genRandomChar(length=1), el['text err_maxbw_msg1']]]
        inval_maxbw.append([random.choice(self.drive_data['maxbw_range'])])
        inval_maxbw.append(['\ue007', el['text err_maxbw_msg1']])
        inval_maxbw.append([str(int(self.drive_data['maxbw_range'][1])+1)+'\ue007', el['text err_maxbw_msg2']])
        inval_maxbw.append([random.choice(self.drive_data['maxbw_range'])])
        inval_dt[el['table hdr_max_mb']] = inval_maxbw
        
        self.step.genStep('Generate test data of negitive validation test for column "%s".' % el['table hdr_mwt'])
        inval_mwt = [[genRandomChar(length=1), el['text err_mwt_msg1']]]
        inval_mwt.append([random.choice(self.drive_data['mwt_range'])])
        inval_mwt.append(['\ue007', el['text err_mwt_msg1']])
        inval_mwt.append([str(random.choice([int(self.drive_data['mwt_range'][0])-1, int(self.drive_data['mwt_range'][1])+1]))+'\ue007', el['text err_mwt_msg2']])
        inval_mwt.append([random.choice(self.drive_data['mwt_range'])])
        inval_dt[el['table hdr_mwt']] = inval_mwt
        
        close_section = self.report.be.icon(attr=self.report.el['icon close_dialog'],ignore_hidden=True).xpath
        btn_apply = self.report.be.button(ui_name=el['button apply'], section=close_section)
        btn_cancel = self.report.be.button(ui_name=el['button cancel'], section=close_section)
        test_data = [[btn_outbd, 'outbound'], [btn_inbd, 'inbound']]
        for td in test_data:
            for key in list(inval_dt.keys()):
                self.step.genStep('Switch to "%s" direction.' % td[1])
                td[0].click(0.5)
                row_num = row=random.randint(1, 10)
                self.report.vtb.select(row_num)
                for i in inval_dt[key]:
                    self.step.genStep('Input value "%s" to colum "%s" in row %s.' % (i[0], key, row_num))
                    self.report.vtb.set(value={key:i[0]})
                    if len(i) != 1:
                        self.step.genStep('Verify error message "%s" is given.' % i[1])
                        time.sleep(1.5)
                        assert_true(self.report.be.text(ui_name=i[1]).is_displayed())
                    else:
                        self.step.genStep('Verify all error message is concealed.')
                        time.sleep(1.5)
                        assert_false(self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg']).is_displayed())
        
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
