import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import org.junit.Test;

import static org.junit.Assert.assertEquals;

public class CalculatorTest {

    @Test
    public void calculateRespectsMultiplicationPrecedence() throws Exception {
        // Arrange: 10 + 5 * 4 + 3 = 33.
        List<Float> numbers = new ArrayList<>(Arrays.asList(10f, 5f, 4f, 3f));
        List<String> operations = new ArrayList<>(Arrays.asList("+", "*", "+"));

        // Calculate is private, so reflection preserves the original application.
        Method calculate = Calculator.class.getDeclaredMethod(
                "Calculate", List.class, List.class);
        calculate.setAccessible(true);
        Field result = Calculator.class.getDeclaredField("finalResult");
        result.setAccessible(true);
        float previousResult = result.getFloat(null);

        try {
            result.setFloat(null, Float.NaN);

            // Act: invoke Calculate directly, without using the expression parser.
            calculate.invoke(null, numbers, operations);

            // Assert: multiplication must be performed before addition.
            assertEquals("10 + 5 * 4 + 3 must equal 33",
                    33.0f, result.getFloat(null), 0.0001f);
        } finally {
            result.setFloat(null, previousResult);
        }
    }
}
