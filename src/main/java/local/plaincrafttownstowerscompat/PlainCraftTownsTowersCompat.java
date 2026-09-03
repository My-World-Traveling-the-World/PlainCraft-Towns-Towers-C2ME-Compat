package local.plaincrafttownstowerscompat;

import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.loader.api.ModContainer;

public final class PlainCraftTownsTowersCompat implements ModInitializer {
    private static final String MOD_ID = "plaincraft-towns-towers-c2me-compat";
    private static final String TARGET_MOD_ID = "t_and_t";
    private static final String PACK_PATH = "towns_towers_c2me_compat";

    @Override
    public void onInitialize() {
        try {
            if (!FabricLoader.getInstance().isModLoaded(TARGET_MOD_ID)) {
                throw new IllegalStateException("Towns and Towers is not loaded");
            }
            ModContainer container = FabricLoader.getInstance()
                    .getModContainer(MOD_ID)
                    .orElseThrow(() -> new IllegalStateException("Missing own mod container"));
            Class<?> identifierClass = Class.forName("net.minecraft.class_2960");
            Object identifier = createIdentifier(identifierClass, MOD_ID, PACK_PATH);
            Class<?> activationClass = Class.forName(
                    "net.fabricmc.fabric.api.resource.ResourcePackActivationType");
            @SuppressWarnings({"rawtypes", "unchecked"})
            Object alwaysEnabled = Enum.valueOf(
                    (Class<? extends Enum>) activationClass.asSubclass(Enum.class),
                    "ALWAYS_ENABLED");
            Class<?> helperClass = Class.forName(
                    "net.fabricmc.fabric.api.resource.ResourceManagerHelper");
            Method register = helperClass.getMethod(
                    "registerBuiltinResourcePack",
                    identifierClass,
                    ModContainer.class,
                    activationClass);
            boolean registered = (boolean) register.invoke(null, identifier, container, alwaysEnabled);
            if (!registered) {
                throw new IllegalStateException("Fabric API rejected the built-in compatibility data pack");
            }
            System.out.println(
                    "[PlainCraft T&T Compat] Always-enabled snowy taiga village decoration fix registered: "
                            + "removed in_square, grass count=4, tall grass count=2.");
        } catch (ReflectiveOperationException exception) {
            throw new IllegalStateException(
                    "Unable to register the Towns and Towers compatibility data pack", exception);
        }
    }

    private static Object createIdentifier(
            Class<?> identifierClass,
            String namespace,
            String path) throws ReflectiveOperationException {
        for (Method method : identifierClass.getMethods()) {
            Class<?>[] parameters = method.getParameterTypes();
            if (Modifier.isStatic(method.getModifiers())
                    && method.getReturnType() == identifierClass
                    && parameters.length == 2
                    && parameters[0] == String.class
                    && parameters[1] == String.class) {
                return method.invoke(null, namespace, path);
            }
        }
        for (Constructor<?> constructor : identifierClass.getDeclaredConstructors()) {
            Class<?>[] parameters = constructor.getParameterTypes();
            if (parameters.length == 2
                    && parameters[0] == String.class
                    && parameters[1] == String.class) {
                constructor.setAccessible(true);
                return constructor.newInstance(namespace, path);
            }
        }
        throw new NoSuchMethodException("No two-string Identifier factory found");
    }
}
