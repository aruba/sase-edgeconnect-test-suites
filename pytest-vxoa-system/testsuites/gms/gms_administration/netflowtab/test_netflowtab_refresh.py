import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.netflowtab,
    pytest.mark.TestNetFlowTabRefresh
]
class TestNetFlowTabRefresh(ReportRefreshTemp, unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" and "Refresh from appliance" buttons.
    author:yizhang
    """
    def init(self):
        self.report = NetFlowTab()
    
    def getUIReport(self):
        self.ui_rep = self.report.tb.data(columns=self.report.el['table edit'], included=False)
        for data in self.ui_rep: data[3] = ','.join(sorted(data[3].split(',')))
    
    def config(self):
        self.el = self.tg.be.el['gms_template_netflow']
        self.settings = [random.choice([True, False]), str(random.randint(1,30))]
        tt = sorted(random.sample(list(self.report.be.dict_filter(self.el, ['lan_', 'wan_']).values()), random.randint(1,4)))
        self.settings.append(','.join(tt))
        ips = genIpAddr(2)
        for i in range(random.randint(0,2)):
            self.settings += [ips[i], str(random.randint(1,65535))]
        while len(self.settings) < 7: self.settings.append('')
        self.step.genStep('Configure values: %s.' % self.settings)
        self.tg.be.checkbox(ui_name=self.el['checkbox flow_exp_en'], ignore_hidden=True).set(True)
        self.tg.be.inputbox(ui_name=self.el['inputbox active_flow_timeout'], ignore_hidden=True).set(self.settings[1])
        tt = [self.el['checkbox wan_tx'], self.el['checkbox wan_rx'], self.el['checkbox lan_tx'], self.el['checkbox lan_rx']]
        for item in tt:
            if item in self.settings[2].split(','): self.tg.be.checkbox(ui_name=item, num=tt.index(item)+1, ignore_hidden=True).set(True)
            else: self.tg.be.checkbox(ui_name=item, num=tt.index(item)+1, ignore_hidden=True).set(False)
        for i in [3,5]:
            if self.settings[i]=='': continue
            self.tg.be.button(ui_name=self.el['button add']).click()
            self.tg.tb.set(value={self.el['table ip']:self.settings[i], self.el['table port']:self.settings[i+1]})
        self.tg.be.checkbox(ui_name=self.el['checkbox flow_exp_en'], ignore_hidden=True).set(self.settings[0])

    def test_NetFlowTabRefresh(self):
        self.reportRefreshTemp()
