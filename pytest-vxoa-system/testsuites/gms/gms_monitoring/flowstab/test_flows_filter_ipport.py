import pytest
from api.common.gms_dependency import *
import re
import time
import socket
import struct

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.test_flows_filter_ipport,
    pytest.mark.skip()
]
class TestFlowsFilterIpport(unittest.TestCase):
    """
    Verify the filter IP and PORT correctly
    author: xjiang 
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        menu = Menu()
        tabnav = TabNav()
        self.currflows = FlowsTab()
        menu.open(self.currflows.menu_nav[0], self.currflows.menu_nav[1])
        tree = DynaTree()
        appname = tree.getAppliances()
        tree.select(appname[random.randint(0,len(appname)-1)])

        self.tgs_info = createAllTgInfos()

        self.ip_port_cols = [self.currflows.el['table ip1'],
                             self.currflows.el['table port1'],
                             self.currflows.el['table ip2'],
                             self.currflows.el['table port2']]
    
    def test_CurrentFlowsFilterIpport(self):
        self.step.genStep("Check if flows table is empty")
        #have to sleep more than 30s due to the icmp or udp timing issue
        assert_true(self.currflows.verifyCurrFlowsCount())

        self.step.genStep("Create iperf flows")
        sendTrafficsOnPortsByIperf(self.tgs_info[0], self.tgs_info[1], ["21"])
        sendTrafficsOnPortsByIperf(self.tgs_info[1], self.tgs_info[0], ["21"])
        for tg_info in self.tgs_info:
            ipaddr = tg_info['datapath_ip']
            ifname = tg_info['datapath_if']
            iplabel = ifname.rstrip() + ":1"
            ipaddr_num = struct.unpack('!L',socket.inet_aton(ipaddr))[0]
            newipaddr =socket.inet_ntoa(struct.pack('!L',ipaddr_num+1))
            tg_info['tgsess'].execute('ifconfig ' + iplabel +' ' + newipaddr + '/24')
            tg_info['datapath_ip'] = newipaddr
        sendTrafficsOnPortsByIperf(self.tgs_info[0], self.tgs_info[1], ["21"])
        sendTrafficsOnPortsByIperf(self.tgs_info[1], self.tgs_info[0], ["21"])
        assert_true(self.currflows.verifyCurrFlowsCount(expected=4))

        ipport_table = self.currflows.data(columns=self.ip_port_cols)
        ipport_cols = list(zip(*ipport_table))
        self.step.genInfo("ipport_cols is %s" % ipport_cols)
        counts = list(map(elmCount, ipport_cols))
        self.step.genInfo("counts is %s" % counts)

        self.step.genStep("Verify only setting one IP filter function")
        ipsset = set(ipport_cols[0]) | set(ipport_cols[2])
        for i in ['1','2']:
            for ip in ipsset:
                expected_entries = []
                for entry in ipport_table:
                    if ip in entry:
                        expected_entries.append(entry)
                self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_ip{}'.format(i)], ignore_hidden=True).set(ip)
                refbtn = self.currflows.be.icon(attr=self.currflows.el['icon refresh_btn'],ignore_hidden=True)
                sec = refbtn.xpath

                assert_equal(self.currflows.be.icon(attr="ui-button-text", ignore_hidden=True, section = sec).text, self.currflows.el['button apply'])
                refbtn.click(2)
                assert_equal(self.currflows.be.icon(attr="ui-button-text", ignore_hidden=True, section = sec).text, self.currflows.el['button def_refresh'])
                exact_entries = self.currflows.data(columns=self.ip_port_cols)
                assert_true(assertRecordsEqual(expected_entries, exact_entries))
            self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_ip{}'.format(i)], ignore_hidden=True).set('0.0.0.0')

        self.step.genStep("Verify setting 2 IP filters function")
        ip1ip2 = set(zip(ipport_cols[0],ipport_cols[2]))
        self.step.genInfo("ip1 and ip2 combinations: %s" % ip1ip2)
        for ips in ip1ip2:
            expected_entries = []
            for entry in ipport_table:
                if ips[0] in entry and ips[1] in entry:
                    expected_entries.append(entry)
            self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_ip1'], ignore_hidden=True).set(ips[0])
            self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_ip2'], ignore_hidden=True).set(ips[1])
            refbtn = self.currflows.be.icon(attr=self.currflows.el['icon refresh_btn'],ignore_hidden=True)
            sec = refbtn.xpath
            
            assert_equal(self.currflows.be.icon(attr="ui-button-text", ignore_hidden=True, section = sec).text, self.currflows.el['button apply'])
            refbtn.click(2)
            assert_equal(self.currflows.be.icon(attr="ui-button-text", ignore_hidden=True, section = sec).text, self.currflows.el['button def_refresh'])
            exact_entries = self.currflows.data(columns=self.ip_port_cols)
            assert_true(assertRecordsEqual(expected_entries, exact_entries))

        self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_ip1'], ignore_hidden=True).set('0.0.0.0')
        self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_ip2'], ignore_hidden=True).set('0.0.0.0')

        self.step.genStep("Verify only setting one PORT filter function")
        port1set = set(ipport_cols[1])
        port2set = set(ipport_cols[3])
        portsset = port1set | port2set - set(['0'])
        for i in ['1','2']:
            for port in portsset:
                expected_entries = []
                for entry in ipport_table:
                    if port in entry:
                        expected_entries.append(entry)
                self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_port{}'.format(i)], ignore_hidden=True).set(port)
                refbtn = self.currflows.be.icon(attr=self.currflows.el['icon refresh_btn'],ignore_hidden=True)
                sec = refbtn.xpath
                assert_equal(self.currflows.be.icon(attr="ui-button-text", ignore_hidden=True, section = sec).text, self.currflows.el['button apply'])
                refbtn.click(2)
                assert_equal(self.currflows.be.icon(attr="ui-button-text", ignore_hidden=True, section = sec).text, self.currflows.el['button def_refresh'])
                exact_entries = self.currflows.data(columns=self.ip_port_cols)
                assert_true(assertRecordsEqual(expected_entries, exact_entries))
            self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_port{}'.format(i)], ignore_hidden=True).set('0')

        self.step.genStep("Verify setting 1 IP and 1 PORT filters function")
        self.step.genInfo("IP and PORT are in same side\n\
                IP1 PORT1 or IP2 PORT2")
        ip1port1 = list(zip(ipport_cols[0],ipport_cols[1]))
        ip2port2 = list(zip(ipport_cols[2],ipport_cols[3]))
        ipport_sameside = list(ip1port1)
        ipport_sameside.extend(ip2port2)
        self.step.genInfo("ip and port combinations on same side: %s" % ipport_sameside)
        ipport_sameside_count = elmCount(ipport_sameside)
        for i in ['1','2']:
            for ipport in ipport_sameside:
                expected_entries = []
                for entry in ipport_table:
                    if list(ipport) == entry[0:2] or list(ipport) == entry[2:]:
                        expected_entries.append(entry)
                self.step.genInfo("expected_entries: %s" % expected_entries)
                self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_ip{}'.format(i)], ignore_hidden=True).set(ipport[0])
                self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_port{}'.format(i)], ignore_hidden=True).set(ipport[1])
                refbtn = self.currflows.be.icon(attr=self.currflows.el['icon refresh_btn'],ignore_hidden=True)
                sec = refbtn.xpath
                assert_equal(self.currflows.be.icon(attr="ui-button-text", ignore_hidden=True, section = sec).text, self.currflows.el['button apply'])
                refbtn.click(2)
                assert_equal(self.currflows.be.icon(attr="ui-button-text", ignore_hidden=True, section = sec).text, self.currflows.el['button def_refresh'])
                exact_entries = self.currflows.data(columns=self.ip_port_cols)
                assert_true(assertRecordsEqual(expected_entries, exact_entries))
            self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_ip{}'.format(i)], ignore_hidden=True).set('0.0.0.0')
            self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_port{}'.format(i)], ignore_hidden=True).set('0')

        for ipport in ipport_sameside_count:
            self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_ip1'], ignore_hidden=True).set(ipport[0])
            self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_port1'], ignore_hidden=True).set(ipport[1])
            assert_true(self.currflows.verifyCurrFlowsCount(expected=ipport_sameside_count[ipport]))
        self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_ip1'], ignore_hidden=True).set('0.0.0.0')
        self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_port1'], ignore_hidden=True).set('0')


        self.step.genInfo("IP and PORT are in different side\n\
                IP1 PORT2 or PORT1 IP2")
        ip1port2 = list(zip(ipport_cols[0],ipport_cols[3]))
        ip2port1 = list(zip(ipport_cols[2],ipport_cols[1]))
        ipport_diffside = list(ip1port2)
        ipport_diffside.extend(ip2port1)
        self.step.genInfo("ip and port combinations on diff sides: %s" % ipport_diffside)
        ipport_diffside_count = elmCount(ipport_diffside)

        for i in ['1','2']:
            for ipport in ipport_diffside:
                expected_entries = []
                for entry in ipport_table:
                    if list(ipport) == [entry[2], entry[1]] or list(ipport) == [entry[0], entry[3]]:
                        expected_entries.append(entry)
                self.step.genInfo("expected_entries: %s" % expected_entries)
                self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_ip{}'.format(i)], ignore_hidden=True).set(ipport[0])
                self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_port{}'.format(3-int(i))], ignore_hidden=True).set(ipport[1])
                refbtn = self.currflows.be.icon(attr=self.currflows.el['icon refresh_btn'],ignore_hidden=True)
                sec = refbtn.xpath
                assert_equal(self.currflows.be.icon(attr="ui-button-text", ignore_hidden=True, section = sec).text, self.currflows.el['button apply'])
                refbtn.click(2)
                assert_equal(self.currflows.be.icon(attr="ui-button-text", ignore_hidden=True, section = sec).text, self.currflows.el['button def_refresh'])
                exact_entries = self.currflows.data(columns=self.ip_port_cols)
                assert_true(assertRecordsEqual(expected_entries, exact_entries))
            self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_ip{}'.format(i)], ignore_hidden=True).set('0.0.0.0')
            self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_port{}'.format(3-int(i))], ignore_hidden=True).set('0')

    def tearDown(self):
        try:
            self.step.genStep("Stop the flows")
            abortSendTrafficsByIperf(self.tgs_info[0],self.tgs_info[1])
            abortSendTrafficsByIperf(self.tgs_info[0],self.tgs_info[1])
            for tg_info in self.tgs_info:
                tg_info['tgsess'].execute('ifconfig ' + 
                        tg_info['datapath_if'] + ':1 ' +'del ' + 
                        tg_info['datapath_ip'])
            clearAllTgInfos(self.tgs_info)
            restoreFlowsFilters()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
