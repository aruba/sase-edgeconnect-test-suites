import pytest
from api.common.gms_dependency import *
from datetime import timedelta

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.server_info,
    pytest.mark.test_server_info,
    pytest.mark.sanity_test
]
class TestGmsServerInfo(unittest.TestCase):
    """
    Verify GMS server information can be displayed correctly
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())

    def __timeStr2TimeDelta(self, timestr):
        dhms = timestr.split()
        i = len(dhms)
        d = 0
        h = 0
        m = 0
        s = 0
        p = '(\d+)([dhms])\s?'
        delta_list = re.findall(p, timestr)
        for i in delta_list:
            if 'd' in i:
                d = int(i[0])
            if 'h' in i:
                h = int(i[0])
            if 'm' in i:
                m = int(i[0])
            if 's' in i:
                s = int(i[0])
        t = timedelta(days=d, hours=h, minutes=m, seconds=s)
        return t


    def test_gmsServerInfo(self):
        menu = Menu()
        si = GmsServerInfo()
        menu.open(si.menu_nav[0], si.menu_nav[1])
        info = si.getReportData(table_from = 'server_info_table', input_cols = [1,3])
        assert_true(info)
        server_info = {}
        for r in info:
            server_info[r[0]] = r[1]
            server_info[r[2]] = r[3]
        si.be.button(ui_name = si.el['button close']).click()
        self.step.genInfo('Server info from UI: %s' % server_info)
        server_info_rest = getGmsRestSession(GmsRestURL.GMSSERVER_INFO)
        self.step.genInfo('Server info from REST: %s' % server_info_rest)
        self.step.genStep('Verify the server info')
        assert_equal(server_info[si.el['text gms_hostname']], server_info_rest['hostName'])
        assert_equal(server_info[si.el['text ip_addr']], server_info_rest['host'])
        assert_equal(server_info[si.el['text sn']], server_info_rest['serialNumber'])
        assert_equal(int(server_info[si.el['text active_user']]), server_info_rest['numActiveUsers'] - 1)

        assert_true(self.__timeStr2TimeDelta(server_info[si.el['text uptime']]) <= self.__timeStr2TimeDelta(server_info_rest['uptime']))
        #assert_equal(server_info[si.el['text load_avg']], server_info_rest['loadAverage'])
        load_avg_pattern = "(\d+\.\d{2}(, )?){3}"
        assert_true(re.match( load_avg_pattern,server_info[si.el['text load_avg']]))
        f = '%a %b %d %H:%M:%S  %Y'
        assert_true(time.strptime(server_info[si.el['text time']], f) <= time.gmtime(server_info_rest['time']))
        assert_equal(server_info[si.el['text os_ver']], server_info_rest['osRev'])
        assert_equal(server_info[si.el['text used_disk_space']], server_info_rest['usedDiskSpace'])
        assert_equal(server_info[si.el['text free_disk_space']], server_info_rest['freeDiskSpace'])
        assert_equal(int(server_info[si.el['text cpus']]), server_info_rest['numCpus'])
        assert_equal(int(server_info[si.el['text mem']]), server_info_rest['memSize']/1024)
        assert_equal(server_info[si.el['text model']], server_info_rest['model'])
        assert_equal(server_info[si.el['text revision']], server_info_rest['hwRev'])

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()


