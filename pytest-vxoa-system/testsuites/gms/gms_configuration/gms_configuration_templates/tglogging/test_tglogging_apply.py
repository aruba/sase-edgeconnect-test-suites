import pytest
from api.common.gms_apmgm_dependency import *
import random
from api.common.table import Table as NewStyleTable

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tglogging,
    pytest.mark.test_tglogging_apply,
    pytest.mark.sanity_test
]
class TestTGLoggingApply(unittest.TestCase):
    """
    Verify log settings can be applied to Appliance successfully.
    author: tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(LoginGms().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tg = TemplateGroupsGms()
        menu = MenuGms()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.group_name = genRandomChar(str_type="alphabet", length=8)
        self.tg.addTempGroup(groupname=self.group_name)
        self.tg.switchTemplate(self.tg.be.el['gms_templates']['link tn_logging'])

    def test_TGLoggingApply(self):
        self.table = NewStyleTable()
        self.el = self.tg.be.el['gms_templates_logging']
        self.el_tg = self.tg.be.el['gms_templates']
        self.loc_logging = self.tg.be.icon(attr=self.el['icon logging']).xpath
        self.loc_tg = self.tg.be.icon(attr=self.el_tg['icon temp_control_panel']).xpath
        self.all_app = []
        appliance = ApMgmGlobals.getAppliance()
        test_app = appliance['mgmt_addr'] + ' ' + '(' + appliance['name'].upper() + ')'
        self.all_app.append("%s" %(appliance['name'].upper()))

        other = ApMgmGlobals.getOtherAppliance()
        self.all_app.append("%s" %(other['name'].upper()))
        self.sel = Sel()
        self.gms_handler = self.sel.getCurrentWindow()
        
        ips = genIpAddr(qty = 2)

        opt_min_severity = self.tg.be.select(ui_name=self.el['select log_cfg_min_severity'], section=self.loc_logging).options
        min_severity = [opt_min_severity[random.randint(0, len(opt_min_severity)-1)], opt_min_severity[random.randint(0, len(opt_min_severity)-1)]]
        
        opt_facility = self.tg.be.select(ui_name=self.el['select log_fac_system'], section=self.loc_logging).options
        facility = [opt_facility[random.randint(0, len(opt_facility)-1)], opt_facility[random.randint(0, len(opt_facility)-1)]]
        
        self.step.genStep("Set web elements with random and correct value.")
        result_dict = self.__setConfigValidation()
        self.__addReceivers(receiver=ips[0], min_level=min_severity[0], facility=facility[0])
        
        self.step.genStep("Verify data in RestURL and URL when apply to an appliance")
        DynaTreeGms().disselect(self.tg.be.el['gms_tree']['link tree_root'])
        DynaTreeGms().select(test_app)
        table_gms = self.table.data()
        self.__apply_and_verify(config=result_dict,specify_table=table_gms, verify_url=False)
        
        self.__delReceivers()
        
        self.step.genStep("Set web elements with random and correct value.")
        self.__delReceivers()
        result_dict = self.__setConfigValidation()
        self.__addReceivers(receiver=ips[1], min_level=min_severity[1], facility=facility[1])

        self.step.genStep("Verify data in RestURL when apply to appliances")
        DynaTreeGms().select(self.tg.be.el['gms_tree']['link tree_root'])
        self.__apply_and_verify(config=result_dict, all_apps=True)

    def __delReceivers(self):
        rule_num = len(self.table.data())
        while  rule_num != 0:
            self.tg.be.icon(attr=self.el['icon del_rule']).click()
            rule_num -= 1

    def __getLogReceiverThrURL(self, other_app = 'no'):
        """
        Get the log receivers through rest URL.
        Return a list like this: 
        """
        rcvrs = applianceGet(RestURL.LOGGING_REMOTE, other_app=other_app)
        rcvrs_list = []
        for rcvr in rcvrs:
            rcvr_list = []
            rcvr_list.append(rcvr['ip'])
            rcvr_list.append(rcvr['self']['min_severity'])
            rcvr_list.append(rcvr['self']['fac'])
            rcvr_list.append('')
            rcvrs_list.append(rcvr_list)
        return rcvrs_list
        
    def __apply_and_verify(self, config, all_apps=False, specify_table=None, verify_url=False):
        self.tg.be.checkbox(ui_name=self.el_tg['link tn_logging'], section=self.loc_tg).set(True)
        self.tg.be.button(ui_name=self.el_tg['button save'], section=self.loc_tg).click(3)
        self.tg.be.button(ui_name=self.el_tg['button apply_templates'], section=self.loc_tg).click(5)
        self.tg.be.button(ui_name=self.el_tg['button apply']).click(3)
        self.tg.waitProgressBarInvisiable()
        tmp = ['no']
        assert_equal(self.el['text apply_success'], self.tg.getApplyStatus()[self.all_app[0]][self.el_tg['link tn_logging']])

        if all_apps:
            assert_equal(self.el['text apply_success'], self.tg.getApplyStatus()[self.all_app[1]][self.el_tg['link tn_logging']])
            tmp.append('yes')
        self.tg.be.button(ui_name=self.el_tg['button close']).click(1)
        
        for i in tmp:
            if specify_table:
                assert_true(assertRecordsEqual(specify_table, self.__getLogReceiverThrURL(other_app = i)))
            else:
                assert_true(assertRecordsEqual(self.table.data(), self.__getLogReceiverThrURL(other_app = i)))
            config_resturl = applianceGet(RestURL.LOGGING_CONFIG, other_app=i)
            assert_equal(config[self.el['select log_cfg_min_severity']],config_resturl['min_priority'])
            assert_equal(config[self.el['inputbox log_cfg_file_size']],config_resturl['threshold_size']/1024/1024)
            assert_equal(config[self.el['inputbox log_cfg_keep_num']],config_resturl['keep_number'])
            assert_equal(config[self.el['select log_fac_system']],config_resturl['system'])
            assert_equal(config[self.el['select log_fac_audit']],config_resturl['auditlog'])
            assert_equal(config[self.el['select log_fac_flow']],config_resturl['flow'])
            if verify_url:
                self.step.genInfo("Verify on the webUI of Appliance.")
                self.sel.switchWindow(self.sel.openNewWindow())
                LoginAp().login()
                vxoa_logging = SupportLogSettingAp()
                assert_equal(config[self.el['select log_cfg_min_severity']], vxoa_logging.be.select(ui_name=vxoa_logging.ens['text log_cfg_min_level']).value)
                assert_equal(str(config[self.el['inputbox log_cfg_file_size']]), str(vxoa_logging.be.inputbox(ui_name=vxoa_logging.ens['text log_cfg_max_size']).value))
                assert_equal(str(config[self.el['inputbox log_cfg_keep_num']]), str(vxoa_logging.be.inputbox(ui_name=vxoa_logging.ens['text log_cfg_keep_num']).value))
                assert_equal(config[self.el['select log_fac_system']], vxoa_logging.be.select(ui_name=vxoa_logging.ens['text log_fac_system']).value)
                assert_equal(config[self.el['select log_fac_audit']], vxoa_logging.be.select(ui_name=vxoa_logging.ens['text log_fac_audit']).value)
                assert_equal(config[self.el['select log_fac_flow']], vxoa_logging.be.select(ui_name=vxoa_logging.ens['text log_fac_flow']).value)
                assert_true(assertRecordsEqual(vxoa_logging.tb.data(), specify_table))
                LogoutAp().logout()
                self.sel.closeCurrentWindow()
                self.sel.switchWindow(self.gms_handler)
                    
        
    def __setConfigValidation(self):
        result = {}
        valid_value = random.randint(int(self.drive_data['file_size_min'][0]), int(self.drive_data['file_size_max'][0]))
        element = self.tg.be.inputbox(ui_name=self.el['inputbox log_cfg_file_size'], axes="following-sibling", section=self.loc_logging)
        self.step.genInfo("Set web elements '%s' with random and correct value '%s'." % (self.el['inputbox log_cfg_file_size'], valid_value))
        element.set(valid_value)
        assert_equal(str(element.value), str(valid_value))
        result[self.el['inputbox log_cfg_file_size']] = valid_value
        
        
        valid_value = random.randint(int(self.drive_data['keep_num_min'][0]), int(self.drive_data['keep_num_max'][0]))
        element = self.tg.be.inputbox(ui_name=self.el['inputbox log_cfg_keep_num'], axes="following-sibling", section=self.loc_logging)
        self.step.genInfo("Set web elements '%s' with random and correct value '%s'." % (self.el['inputbox log_cfg_keep_num'], valid_value))
        element.set(valid_value)
        assert_equal(str(element.value), str(valid_value))
        result[self.el['inputbox log_cfg_keep_num']] = valid_value
        
        for key,val in list(self.tg.be.dict_filter(self.el,['select']).items()):
            element = self.tg.be.auto_detect(element_type=key,ui_name=val, section=self.loc_logging, axes="following-sibling")
            opt = element.options
            self.step.genInfo('options : %s' % opt)
            value = opt[random.randint(0, len(opt) - 1)]
            self.step.genInfo("Set web elements '%s' with random and correct value '%s'." % (val, value))
            element.set(value=value)
            assert_equal(element.value, value)
            result[val] = value
                    
        return result

    def __addReceivers(self, receiver, min_level, facility):
        self.tg.be.button(ui_name=self.el['button add'], section=self.loc_logging).click(1)
        self.table.set(value={self.el['table hdr_receiver']:receiver})
        self.table.set(value={self.el['table hdr_min_level']:min_level})
        self.table.set(value={self.el['table hdr_facility']:facility})
        assert_true([receiver, min_level, facility, ''] in self.table.data())
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_handler)
            self.step.genStep("Apply the default templates to appliances")
            self.tg.be.select(section=self.loc_tg,comment='Template group selection').set(self.el_tg['default_temp_group'])
            time.sleep(5)
            self.tg.be.checkbox(ui_name=self.el_tg['link tn_logging'], section=self.loc_tg).set(True)
            self.tg.be.button(ui_name=self.el_tg['button apply_templates'], section=self.loc_tg).click(1)
            self.tg.be.button(ui_name=self.el_tg['button apply']).click(5)
            self.tg.be.button(ui_name=self.el_tg['button close']).click(1)
            self.tg.delTempGroup(groupnames=self.group_name)
            LogoutGms().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
