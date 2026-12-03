import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.loggingtab,
    pytest.mark.TestLoggingTabRefresh
]
class TestLoggingTabRefresh(ReportRefreshTemp, unittest.TestCase):
    """
    Verify that 'Refresh' function works well.
    author:tzhao
    """
    def init(self):
        self.report = LoggingTab()
        self.tg = TemplateGroups()
    
    def test_LoggingTabRefresh(self):
        self.reportRefreshTemp()

    def getGmsDB(self):
        #Hook the 'getGmsDB' method for getting data from GMS database.
        config_val = self.report.parseNeConfig(selNeConfig(rest_url=self.report.rest[0]))
        receiver = self.report.parseNeConfig(selNeConfig(rest_url=self.report.rest[1]), flag='receiver')
        config_val[0].extend(receiver[0][1:])
        config_val[1].extend(receiver[1][1:])
        self.gms_db = config_val
        
    def getRest(self):
        #Hook the 'getRest' method for getting data from Rest API.
        config_rest1 = applianceGet(self.report.rest[0], other_app='no')
        receiver_rest1 = applianceGet(self.report.rest[1], other_app='no')
        config_rest2 = applianceGet(self.report.rest[0], other_app='yes')
        receiver_rest2 = applianceGet(self.report.rest[1], other_app='yes')
        rest_config = [[self.app1['name'].upper(),config_rest1], [self.app2['name'].upper(), config_rest2]]
        rest_receiver = [[self.app1['name'].upper(),receiver_rest1], [self.app2['name'].upper(), receiver_rest2]]
        config_val = self.report.parseNeConfig(rest_config)
        receiver = self.report.parseNeConfig(rest_receiver, flag='receiver')
        config_val[0].extend(receiver[0][1:])
        config_val[1].extend(receiver[1][1:])
        self.ap_rst = config_val
        
    def getUIReport(self):
        #Hook the 'getUIReport' method for getting data from UI report.
        table_data = self.report.tb.data(columns=['Edit'], included=False)
        self.ui_rep = []
        for i,data in enumerate(table_data):
            self.ui_rep.append(data[:7])
            receiver = []
            rcvr = data[7:10]
            receiver.append(rcvr)
            rcvr = data[10:13]
            receiver.append(rcvr)
            receiver = sorted(receiver)
            self.ui_rep[i].extend(receiver[0])
            self.ui_rep[i].extend(receiver[1])
        
    def config(self): 
        """
        Modify the logging settings in GMS-> Template-> Logging
        """
        tg_logging = self.tg.be.el['gms_templates_logging']
        loc_logging = self.tg.be.icon(attr=tg_logging['icon logging']).xpath
        loc_tg = self.tg.be.icon(attr=self.tg.be.el['gms_templates']['icon temp_control_panel']).xpath
        
        valid_value = random.randint(int(self.drive_data['file_size_min'][0]), int(self.drive_data['file_size_max'][0]))
        element = self.tg.be.inputbox(ui_name=tg_logging['inputbox log_cfg_file_size'], axes="following-sibling", section=loc_logging)
        self.step.genInfo("Set web elements '%s' with random and correct value '%s'." % (tg_logging['inputbox log_cfg_file_size'], valid_value))
        element.set(valid_value)
        
        
        valid_value = random.randint(int(self.drive_data['keep_num_min'][0]), int(self.drive_data['keep_num_max'][0]))
        element = self.tg.be.inputbox(ui_name=tg_logging['inputbox log_cfg_keep_num'], axes="following-sibling", section=loc_logging)
        self.step.genInfo("Set web elements '%s' with random and correct value '%s'." % (tg_logging['inputbox log_cfg_keep_num'], valid_value))
        element.set(valid_value)
        
        for key,val in list(self.tg.be.dict_filter(tg_logging,['select']).items()):
            element = self.tg.be.auto_detect(element_type=key,ui_name=val, section=loc_logging, axes="following-sibling")
            opt = element.options
            self.step.genInfo('options : %s' % opt)
            value = random.choice(opt)
            self.step.genInfo("Set web elements '%s' with random and correct value '%s'." % (val, value))
            element.set(value=value)
        
        receiver_ip = genIpAddr(qty=2)
        
        for ip in receiver_ip:
            self.tg.be.button(ui_name=tg_logging['button add'], section=loc_logging).click(1)
            self.tg.tb.set(value={tg_logging['table hdr_receiver']:ip})