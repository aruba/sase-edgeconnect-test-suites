import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.platforms_alarms,
    pytest.mark.TestNexthopUnreachable
]
class TestNexthopUnreachable(TestCase):
    """
    vxoa-2926:Verify WAN next-hop unreachable alarm
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spa_session = ApplianceSession(ApMgmGlobals.getAppliance()) # Appliance A session
        self.unreachable_alarm = self.drive_data['unreachable_alarm'][0]
    
    def __nexthop(self, info=None):
        """
        Get/Set nexthop.
        info: None - not set anything, a list - set nexthop with the list value
        return: subnet ip and nexthop
        """
        systeminfo = getSystemInfo(self.spa_session)
        if systeminfo['System Mode'] == "bridge":
            if info!=None:
                self.spa_session.execute('system mode bridge ip %s %s nexthop %s' % (info[0], info[1], info[2]))
                self.spa_session.execute('write memory')
            response = self.spa_session.execute('show system')
            ip= re.findall(r'IP Address.*:\s*(.*)(/\d*)', response)[0]
            nexthop = re.findall(r'Next Hop:\s*(\S*\d)', response)[0]
            self.step.genInfo('IP: %s, %s, nexthop: %s.' % (ip[0], ip[1], nexthop))
            return [ip[0], ip[1], nexthop]
        elif systeminfo['System Mode'] == "router-inline":
            first_wan = ""
            cmd = [x for x in ApMgmGlobals.getAppliance()['init_script'].split('\r\n') if 'system router' in x and 'wan' in x][0]
            fields = cmd.split()
            first_wan = fields[2]

            cmd = [x for x in ApMgmGlobals.getAppliance()['init_script'].split('\r\n') if 'system router' in x and 'nexthop' in x and first_wan in x][0]
            fields = cmd.split()
            #['system', 'router', 'rtr3', 'ip', '<redacted-ip>', '/24', 'nexthop', '<redacted-ip>', 'vlan', '0']
            self.step.genInfo('IP: %s, %s, nexthop: %s.' % (fields[4], fields[5], fields[7]))
            if info != None:
                self.spa_session.execute('no system router %s' % (first_wan))
                self.spa_session.execute('system router %s create interface wan0 wan' % (first_wan))
                self.spa_session.execute('system router %s ip %s /24 nexthop %s vlan 0' % (first_wan, info[0], info[2]))
                self.spa_session.execute('system router %s ip %s outbound-max-bw 4000' % (first_wan, info[0]))
                self.spa_session.execute('system router %s ip %s label 1' % (first_wan, info[0]))
                self.spa_session.execute('write memory')
            return [fields[4], fields[5], fields[7]]
    
    def __searchAlarm(self, alarm):
        """
        Verify specific alarm returned by command "show alarms" is shown.
        alarm: alarm description
        return: a list, if alarm can be found, return the alarm description, if not found, return a null list
        """
        for i in range(6):
            response = self.spa_session.execute('show alarms')
            retVal = re.findall(r'%s' % alarm, response)
            if retVal: break
            else: time.sleep(10)
        self.step.genInfo(response)
        return retVal
        
    def test_NexthopUnreachable(self):
        self.step.genStep('Verify there is no alarm "WAN next-hop unreachable" in both CLI and WebUI.')
        assert_false(self.__searchAlarm(self.unreachable_alarm))
        
        self.step.genStep('Modify the next hop address to an unreachable address.')
        self.orig_nexthop = self.__nexthop()
        self.__nexthop([self.orig_nexthop[0], self.orig_nexthop[1], re.findall(r'.*\.', self.orig_nexthop[2])[0] + str(random.randint(100, 255))])
        
        self.step.genStep('Verify there is an alarm "WAN next-hop unreachable" in both CLI and WebUI.')
        assert_true(self.__searchAlarm(self.unreachable_alarm))
        
    def tearDown(self):
        try:
            self.__nexthop(self.orig_nexthop)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spa_session.execute("write memory")
            self.spa_session.close()
            time.sleep(15)
