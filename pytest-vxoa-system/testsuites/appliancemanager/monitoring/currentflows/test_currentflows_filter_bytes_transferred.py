import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.currentflowsTC_15,
    pytest.mark.skip()
]
class TestFltBytesTransferred(unittest.TestCase):
    """
    Verify the filter Bytes Transferred works correctly
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.cf = CurrentFlows()
        
    def test_FltBytesTransferred(self):
        el_section = self.cf.be.icon(attr=self.cf.el['icon el_section']).xpath
        self.cf.be.button(ui_name=self.cf.el['button def_customize'], section=el_section).click(1)
        self.cf.be.checkbox(ui_name=self.cf.el['checkbox customize_out_rx_bytes']).set(True)
        self.cf.be.checkbox(ui_name=self.cf.el['checkbox customize_out_tx_bytes']).set(True)
        self.cf.be.checkbox(ui_name=self.cf.el['checkbox customize_inb_rx_bytes']).set(True)
        self.cf.be.checkbox(ui_name=self.cf.el['checkbox customize_inb_tx_bytes']).set(True)
        self.cf.be.button(ui_name=self.cf.el['button ok'], ignore_hidden=True).click(1)
        
        self.step.genStep("Verify current flows table is empty")
        assert_true(self.cf.verifyCurrFlowsCount())
        self.step.genStep("Generate a flow")
        self.tgnfos = createAllTgInfos()
        sendTrafficsOnPortsByIperf(self.tgnfos[1], self.tgnfos[0], ['21'])
        assert_true(self.cf.verifyCurrFlowsCount(5, 0, 1))
        self.step.genStep("Wait for 8 minutes...")
        time.sleep(480)
        self.cf.be.button(ui_name=self.cf.el['button def_refresh'], section=el_section).click(1)
        self.step.genStep("Verify total bytes by applying filter 'Bytes Transferred - Total'")
        self.cf.be.button(ui_name=self.cf.el['button def_total']).click(1)
        total_bytes = []
        entries = self.cf.tb.data()[0]
        for i in entries[-5:-1]:
            total_bytes.append(int(i.replace(",", "")))
        total_bytes += [int(x) for x in entries[-1][:-1].split('M\n')]
        self.step.genStep("Verify last 5m bytes by applying filter 'Bytes Transferred - Last 5m'")
        self.cf.be.button(ui_name=self.cf.el['button def_last_5m']).click(1)
        last5m_bytes = []
        entries = self.cf.tb.data()[0]
        for i in entries[-5:-1]:
            last5m_bytes.append(int(i.replace(",", "")))
        last5m_bytes += [int(x) for x in entries[-1][:-1].split('M\n')]
        self.step.genStep("Verify last 5m bytes are smaller than the total bytes")
        for i in range(len(total_bytes)):
            self.step.genInfo("last 5m bytes: %s, total bytes: %s" % (last5m_bytes[i], total_bytes[i]))
            assert_true(last5m_bytes[i] < total_bytes[i])
        
    def tearDown(self):
        try:
            self.step.genStep("Stop the flows")
            abortSendTrafficsByIperf(self.tgnfos[0], self.tgnfos[1])
            clearAllTgInfos(self.tgnfos)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
