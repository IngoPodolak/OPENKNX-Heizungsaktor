#include "HeizungsaktorModul.h"
#include "OpenKNX.h"

void setup()
{
    const uint8_t firmwareRevision = 2;

    openknx.init(firmwareRevision);
    openknx.addModule(1, openknxHeizungsaktorModul);
    openknx.setup();
}

void loop()
{
    openknx.loop();
}
