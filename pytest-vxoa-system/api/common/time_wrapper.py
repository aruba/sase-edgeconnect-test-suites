import functools
import time
import logging
from datetime import datetime
#from api.common.globals import GmsTestGlobals,ApMgmGlobals
#from api.common.utils import printCliError,compareVersion
"""This wrapper gets the elapsed time of any independent function or a testcase using @func_elasped_time decorator
   @capture_elasped_time_for_class_methods decorator gets the elapsed time of any method under the class
   usage: import time_wrapper.py into your testcase file or template file and use the mentioned decorator on top of your testcase or template class"""

def func_elasped_time(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logging.info("_________timer starts_________")
        before = datetime.now()
        value = func(*args, **kwargs)
	after = datetime.now()
        run_time = after - before
        logging.info("************** elapsed Time for {} in {} ".format(repr(func.__name__), run_time))
        return value

    return wrapper

def time_this(func):
    def wrapped(*args, **kwargs):
        logging.info("_________timer starts_________")
        before = datetime.now()
        x = func(*args, **kwargs)
        after = datetime.now()
        logging.info("**************** elapsed Time = {0} **\n".format(after - before))
        return x

    return wrapped


def capture_elasped_time_for_class_methods(Cls):
    # decoration body - doing nothing really since we need to wait until the decorated object is instantiated
    class Wrapper(object):
        def __init__(self, *args, **kwargs):
            #print(f"__init__() called with args: {args} and kwargs: {kwargs}")
            self.decorated_obj = Cls(*args, **kwargs)

        def __getattribute__(self, s):
            try:
                x = super(Wrapper,self).__getattribute__(s)
                return x
            except AttributeError:
                pass
            x = self.decorated_obj.__getattribute__(s)
            if type(x) == type(self.__init__):  # it is an instance method
                #print(f"attribute belonging to decorated_obj: {s}")
                return time_this(x)  # this is equivalent of just decorating the method with time_this
            else:
                return x

    return Wrapper  # decoration ends here



