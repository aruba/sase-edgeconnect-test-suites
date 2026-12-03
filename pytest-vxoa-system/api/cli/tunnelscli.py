from conftest import assert_equal
from conftest import assert_false
from conftest import assert_true
import time, logging, re

class TunnelsCli(object):
    """
    Used to get tunnels from CLI.
    """
    def verifyTunnelUp(self, spsession, tunnel, loops=24, interval=10):
        """
        spsession: session for appliance
        tunnel: tunnel name
        loops: default value, 24
        interval: default value, 10
        """
        logging.info("Verify tunnel %s is up." % tunnel)
        for i in range(loops):
            state = spsession.execute("show interfaces tunnel %s summary" % tunnel)
            if "Up - " in state:
                return True
            time.sleep(interval)
        return False

    def verifyTunnelsUpCount(self, spsession, max_tun, loops=10, interval=10, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        logging.info("Verify expected number of tunnels are created and up/active on %s." % spsession.hostname)
        enough_tunnels = False
        for j in range(loops):
            logging.info("loops: %s, executing show tunnel summary on %s" % (j, spsession.hostname))
            response = spsession.execute("show tunnel summary")
            count1 = response.count("Up - ")
            count2 = len(re.findall("passThrough_.*Up - ", response))
            if passthroughinclude:
                count = count1
                logging.info("%s tunnels are created and up/active on %s." % (count, spsession.hostname))
            else:
                count = count1 - count2
                if count > 0:
                    logging.info("%s tunnels are created and up/active except passThrough tunnels on %s." % (count, spsession.hostname))
                else:
                    logging.info("0 tunnels are created and up/active %s." % spsession.hostname)
            if count == max_tun:
                enough_tunnels = True
                break
            time.sleep(interval)
        assert_true(enough_tunnels, "Expected number of up tunnels are not setup on %s." % spsession.hostname)
