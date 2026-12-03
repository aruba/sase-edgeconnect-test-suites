import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
from datetime import timedelta

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_report_export
]
class TestShaperTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: wchen
    """
    def init(self):
        self.report = ShaperTab()
        self.file_name = 'shaperReport-%m-%d-%Y.csv'
        self.file_title = 'Outbound Shaper Report'
        self.file_title2 = 'Inbound Shaper Report'
        
    def config(self):
        el = self.tg.be.el['gms_templates_shaper']

        self.temp = self.tg.el['link tn_shaper']
        self.step.genStep("Switch to '%s'." % self.temp)
        self.tg.be.link(ui_name=self.temp, section=self.tg.be.icon(attr=self.tg.el['icon temp_control_panel']).xpath).click(2)
        
        sec_inbd = self.tg.be.icon(attr=el['icon cmn_block'], num=1).xpath
        btn_inbd = self.tg.be.button(ui_name=el['button def_inbound'])
        
        self.step.genStep("Switch to inbound and add a new shaper.")
        btn_inbd.click(1)
        self.tg.be.button(ui_name=el['button def_add_shaper'], section=sec_inbd).click(0.5)

    def parseTable(self):
        self.exp_header = [x for x in self.report.tb.header if x not in self.columns[0]]
        self.exp_data = self.report.tb.data(columns=self.exp_header)
        self.report.be.button(ui_name=self.report.el['button inbound']).click()
        tb_dt = self.report.tb.data(columns=self.exp_header)
        self.exp_data.extend(tb_dt)
        header = self.content[3]
        self.act_header = [x for x in header if x in self.exp_header]
        header_index = [header.index(x) for x in self.act_header]
        self.act_data = [[' '.join(y[x].split()) for x in header_index] for y in self.content[4:24]+self.content[30:]]

    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))

    def verifyTitleTime(self):
        for act_ttl, exp_ttl, tm in [[self.content[0][0], self.file_title, self.content[1][0]], [self.content[26][0], self.file_title2, self.content[27][0]+self.content[27][1]]]:
            self.step.genInfo('Exp title: %s, Act title: %s.' % (exp_ttl, act_ttl))
            assert_equal(exp_ttl, act_ttl)
            time_str = tm.split()
            self.act_time = datetime.strptime("%s %s %s %s %s" % (time_str[2], time_str[3][0:-2], time_str[4], time_str[5], time_str[6]), '%b %d %Y %I:%M:%S %p')
            self.step.genInfo('Exp time: %s, Act time: %s.' % (self.exp_time, self.act_time))
            assert_true(self.exp_time - self.act_time < timedelta(seconds=25))
    
    def test_shaperTabExport(self):
        self.reportExportTemp(config_req=True)
