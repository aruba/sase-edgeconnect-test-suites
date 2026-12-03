import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.TestAppMgmtShaperNegTable
]
class TestAppMgmtShaperNegTable(unittest.TestCase):
    """
    sel-29 & sel-855:Verify the validations for the fields in shaper table for both inbound and outbound.
    author:bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_AppMgmtShaperNegTable(self):
        shaper = Shaper()
        el = shaper.el
        self.step.genStep('Add a new shaper for inbound.')
        btn_inbd = shaper.be.button(ui_name=el['button def_inbound'])
        btn_outbd = shaper.be.button(ui_name=el['button def_outbound'])
        btn_inbd.click(0.5)
        shaper.be.button(ui_name=el['button def_add_shaper']).click(0.5)
        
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
        
        btn_apply = shaper.be.button(ui_name=el['button apply'])
        btn_cancel = shaper.be.button(ui_name=el['button cancel'])
        test_data = [[btn_outbd, 'outbound'], [btn_inbd, 'inbound']]
        for td in test_data:
            for key in list(inval_dt.keys()):
                self.step.genStep('Switch to "%s" direction.' % td[1])
                td[0].click(0.5)
                row_num = row=random.randint(1, 10)
                shaper.tb.select(row_num)
                for i in inval_dt[key]:
                    self.step.genStep('Input value "%s" to colum "%s" in row %s.' % (i[0], key, row_num))
                    shaper.tb.set(value={key:i[0]})
                    if len(i) != 1:
                        self.step.genStep('Verify error message "%s" is given.' % i[1])
                        time.sleep(1.5)
                        assert_true(shaper.be.text(ui_name=i[1]).is_displayed())
                        #self.step.genStep('Verify button apply is disabled and cancel is enabled.')
                        #assert_true(btn_cancel.is_enabled())
                        #assert_false(btn_apply.is_enabled())
                    else:
                        self.step.genStep('Verify all error message is concealed.')
                        time.sleep(1.5)
                        assert_false(shaper.be.icon(attr=shaper.be.el['common_element']['icon global_msg']).is_displayed())
                        #self.step.genStep('Verify buttons apply and cancel are enabled.')
                        #assert_true(btn_cancel.is_enabled())
                        #assert_true(btn_apply.is_enabled())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

