# Inspeksi Kode Kurasi Manual Type-4 (Top 72, `clone_prob >= 0.95`)

- **Total Pasangan**: `72`
- **Ambang `clone_prob`**: `>= 0.95`

---

## Rank #1 — Stage-1 Pair #362 (`same_class`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.999470** (`prob_ab=0.999558`, `prob_ba=0.999382`) |
| `prob_diff` | `0.000176` |
| `semantic_sim` (Stage-1) | `0.6149` |
| `token_jaccard` (Type-2) | `0.3725` |
| `token_seq_ratio` (Type-2) | `0.4286` |
| `scope` | `same_class` |
| `return_type` | `void` |

### Metode A — `ChartUtils.writeChartAsJPEG`
- **Lokasi**: `src/main/java/org/jfree/chart/ChartUtils.java:395-405` (`9` baris efektif)
- **Signature**: `public static void writeChartAsJPEG(OutputStream out, JFreeChart chart, int width, int height, ChartRenderingInfo info) throws IOException`

```java
    public static void writeChartAsJPEG(OutputStream out, JFreeChart chart,
            int width, int height, ChartRenderingInfo info)
            throws IOException {

        Args.nullNotPermitted(out, "out");
        Args.nullNotPermitted(chart, "chart");
        BufferedImage image = chart.createBufferedImage(width, height,
                BufferedImage.TYPE_INT_RGB, info);
        EncoderUtil.writeBufferedImage(image, ImageFormat.JPEG, out);

    }
```

### Metode B — `ChartUtils.writeBufferedImageAsPNG`
- **Lokasi**: `src/main/java/org/jfree/chart/ChartUtils.java:580-586` (`6` baris efektif)
- **Signature**: `public static void writeBufferedImageAsPNG(OutputStream out, BufferedImage image, boolean encodeAlpha, int compression) throws IOException`

```java
    public static void writeBufferedImageAsPNG(OutputStream out,
            BufferedImage image, boolean encodeAlpha, int compression)
            throws IOException {

        EncoderUtil.writeBufferedImage(image, ImageFormat.PNG, out,
                compression, encodeAlpha);
    }
```

---

## Rank #2 — Stage-1 Pair #297 (`same_class`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.999379** (`prob_ab=0.999527`, `prob_ba=0.999231`) |
| `prob_diff` | `0.000296` |
| `semantic_sim` (Stage-1) | `0.6359` |
| `token_jaccard` (Type-2) | `0.3585` |
| `token_seq_ratio` (Type-2) | `0.4722` |
| `scope` | `same_class` |
| `return_type` | `void` |

### Metode A — `ChartUtils.writeChartAsJPEG`
- **Lokasi**: `src/main/java/org/jfree/chart/ChartUtils.java:422-432` (`9` baris efektif)
- **Signature**: `public static void writeChartAsJPEG(OutputStream out, float quality, JFreeChart chart, int width, int height, ChartRenderingInfo info) throws IOException`

```java
    public static void writeChartAsJPEG(OutputStream out, float quality,
            JFreeChart chart, int width, int height, ChartRenderingInfo info)
            throws IOException {

        Args.nullNotPermitted(out, "out");
        Args.nullNotPermitted(chart, "chart");
        BufferedImage image = chart.createBufferedImage(width, height,
                BufferedImage.TYPE_INT_RGB, info);
        EncoderUtil.writeBufferedImage(image, ImageFormat.JPEG, out, quality);

    }
```

### Metode B — `ChartUtils.writeBufferedImageAsPNG`
- **Lokasi**: `src/main/java/org/jfree/chart/ChartUtils.java:580-586` (`6` baris efektif)
- **Signature**: `public static void writeBufferedImageAsPNG(OutputStream out, BufferedImage image, boolean encodeAlpha, int compression) throws IOException`

```java
    public static void writeBufferedImageAsPNG(OutputStream out,
            BufferedImage image, boolean encodeAlpha, int compression)
            throws IOException {

        EncoderUtil.writeBufferedImage(image, ImageFormat.PNG, out,
                compression, encodeAlpha);
    }
```

---

## Rank #3 — Stage-1 Pair #270 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.998644** (`prob_ab=0.998693`, `prob_ba=0.998595`) |
| `prob_diff` | `0.000098` |
| `semantic_sim` (Stage-1) | `0.6451` |
| `token_jaccard` (Type-2) | `0.4281` |
| `token_seq_ratio` (Type-2) | `0.4295` |
| `scope` | `same_package` |
| `return_type` | `void` |

### Metode A — `DefaultKeyedValues2D.setValue`
- **Lokasi**: `src/main/java/org/jfree/data/DefaultKeyedValues2D.java:298-324` (`24` baris efektif)
- **Signature**: `public void setValue(Number value, R rowKey, C columnKey)`

```java
    public void setValue(Number value, R rowKey, C columnKey) {

        DefaultKeyedValues row;
        int rowIndex = getRowIndex(rowKey);

        if (rowIndex >= 0) {
            row = this.rows.get(rowIndex);
        }
        else {
            row = new DefaultKeyedValues();
            if (this.sortRowKeys) {
                rowIndex = -rowIndex - 1;
                this.rowKeys.add(rowIndex, rowKey);
                this.rows.add(rowIndex, row);
            }
            else {
                this.rowKeys.add(rowKey);
                this.rows.add(row);
            }
        }
        row.setValue(columnKey, value);

        int columnIndex = this.columnKeys.indexOf(columnKey);
        if (columnIndex < 0) {
            this.columnKeys.add(columnKey);
        }
    }
```

### Metode B — `KeyedObjects2D.removeObject`
- **Lokasi**: `src/main/java/org/jfree/data/KeyedObjects2D.java:285-339` (`47` baris efektif)
- **Signature**: `public void removeObject(R rowKey, C columnKey)`

```java
    public void removeObject(R rowKey, C columnKey) {
        int rowIndex = getRowIndex(rowKey);
        if (rowIndex < 0) {
            throw new UnknownKeyException("Row key (" + rowKey
                    + ") not recognised.");
        }
        int columnIndex = getColumnIndex(columnKey);
        if (columnIndex < 0) {
            throw new UnknownKeyException("Column key (" + columnKey
                    + ") not recognised.");
        }
        setObject(null, rowKey, columnKey);

        // 1. check whether the row is now empty.
        boolean allNull = true;
        KeyedObjects row = (KeyedObjects) this.rows.get(rowIndex);

        for (int item = 0, itemCount = row.getItemCount(); item < itemCount;
             item++) {
            if (row.getObject(item) != null) {
                allNull = false;
                break;
            }
        }

        if (allNull) {
            this.rowKeys.remove(rowIndex);
            this.rows.remove(rowIndex);
        }

        // 2. check whether the column is now empty.
        allNull = true;

        for (int item = 0, itemCount = this.rows.size(); item < itemCount;
             item++) {
            row = (KeyedObjects) this.rows.get(item);
            int colIndex = row.getIndex(columnKey);
            if (colIndex >= 0 && row.getObject(colIndex) != null) {
                allNull = false;
                break;
            }
        }

        if (allNull) {
            for (int item = 0, itemCount = this.rows.size(); item < itemCount;
                 item++) {
                row = (KeyedObjects) this.rows.get(item);
                int colIndex = row.getIndex(columnKey);
                if (colIndex >= 0) {
                    row.removeValue(colIndex);
                }
            }
            this.columnKeys.remove(columnKey);
        }
    }
```

---

## Rank #4 — Stage-1 Pair #11 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.998620** (`prob_ab=0.998777`, `prob_ba=0.998463`) |
| `prob_diff` | `0.000314` |
| `semantic_sim` (Stage-1) | `0.8111` |
| `token_jaccard` (Type-2) | `0.4243` |
| `token_seq_ratio` (Type-2) | `0.4425` |
| `scope` | `cross_package` |
| `return_type` | `Range` |

### Metode A — `WaterfallBarRenderer.findRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/category/WaterfallBarRenderer.java:234-271` (`34` baris efektif)
- **Signature**: `@Override public Range findRangeBounds(CategoryDataset dataset)`

```java
    @Override
    public Range findRangeBounds(CategoryDataset dataset) {
        if (dataset == null) {
            return null;
        }
        boolean allItemsNull = true; // we'll set this to false if there is at
                                     // least one non-null data item...
        double minimum = 0.0;
        double maximum = 0.0;
        int columnCount = dataset.getColumnCount();
        for (int row = 0; row < dataset.getRowCount(); row++) {
            double runningTotal = 0.0;
            for (int column = 0; column <= columnCount - 1; column++) {
                Number n = dataset.getValue(row, column);
                if (n != null) {
                    allItemsNull = false;
                    double value = n.doubleValue();
                    if (column == columnCount - 1) {
                        // treat the last column value as an absolute
                        runningTotal = value;
                    }
                    else {
                        runningTotal = runningTotal + value;
                    }
                    minimum = Math.min(minimum, runningTotal);
                    maximum = Math.max(maximum, runningTotal);
                }
            }

        }
        if (!allItemsNull) {
            return new Range(minimum, maximum);
        }
        else {
            return null;
        }

    }
```

### Metode B — `DatasetUtils.iterateRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:907-965` (`56` baris efektif)
- **Signature**: `public static <R extends Comparable<R>, C extends Comparable<C>> Range iterateRangeBounds(CategoryDataset<R, C> dataset, boolean includeInterval)`

```java
    public static <R extends Comparable<R>, C extends Comparable<C>> Range 
            iterateRangeBounds(CategoryDataset<R, C> dataset,
            boolean includeInterval) {
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int rowCount = dataset.getRowCount();
        int columnCount = dataset.getColumnCount();
        if (includeInterval && dataset instanceof IntervalCategoryDataset) {
            // handle the special case where the dataset has y-intervals that
            // we want to measure
            @SuppressWarnings("unchecked")
            IntervalCategoryDataset<R, C> icd = (IntervalCategoryDataset) dataset;
            Number value, lvalue, uvalue;
            for (int row = 0; row < rowCount; row++) {
                for (int column = 0; column < columnCount; column++) {
                    value = icd.getValue(row, column);
                    double v;
                    if ((value != null)
                            && !Double.isNaN(v = value.doubleValue())) {
                        minimum = Math.min(v, minimum);
                        maximum = Math.max(v, maximum);
                    }
                    lvalue = icd.getStartValue(row, column);
                    if (lvalue != null
                            && !Double.isNaN(v = lvalue.doubleValue())) {
                        minimum = Math.min(v, minimum);
                        maximum = Math.max(v, maximum);
                    }
                    uvalue = icd.getEndValue(row, column);
                    if (uvalue != null
                            && !Double.isNaN(v = uvalue.doubleValue())) {
                        minimum = Math.min(v, minimum);
                        maximum = Math.max(v, maximum);
                    }
                }
            }
        }
        else {
            // handle the standard case (plain CategoryDataset)
            for (int row = 0; row < rowCount; row++) {
                for (int column = 0; column < columnCount; column++) {
                    Number value = dataset.getValue(row, column);
                    if (value != null) {
                        double v = value.doubleValue();
                        if (!Double.isNaN(v)) {
                            minimum = Math.min(minimum, v);
                            maximum = Math.max(maximum, v);
                        }
                    }
                }
            }
        }
        if (minimum == Double.POSITIVE_INFINITY) {
            return null;
        }
        else {
            return new Range(minimum, maximum);
        }
    }
```

---

## Rank #5 — Stage-1 Pair #233 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.998469** (`prob_ab=0.998703`, `prob_ba=0.998235`) |
| `prob_diff` | `0.000468` |
| `semantic_sim` (Stage-1) | `0.6559` |
| `token_jaccard` (Type-2) | `0.3531` |
| `token_seq_ratio` (Type-2) | `0.4634` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `JSONArray.writeJSONString`
- **Lokasi**: `src/main/java/org/jfree/data/json/impl/JSONArray.java:66-92` (`25` baris efektif)
- **Signature**: `public static void writeJSONString(List list, Writer out) throws IOException`

```java
    public static void writeJSONString(List list, Writer out) 
            throws IOException {
        if (list == null) {
            out.write("null");
            return;
        }
        
        boolean first = true;
        Iterator iter = list.iterator();
        out.write('[');
        while (iter.hasNext()) {
            if (first) {
                first = false;
            }
            else {
                out.write(',');
            }
            
            Object value = iter.next();
            if (value == null) {
                out.write("null");
                continue;
            }
            JSONValue.writeJSONString(value, out);
        }
        out.write(']');
    }
```

### Metode B — `JSONUtils.writeKeyedValues2D`
- **Lokasi**: `src/main/java/org/jfree/data/json/JSONUtils.java:149-197` (`48` baris efektif)
- **Signature**: `public static void writeKeyedValues2D(KeyedValues2D data, Writer writer) throws IOException`

```java
    public static void writeKeyedValues2D(KeyedValues2D data, Writer writer) 
            throws IOException {
        Args.nullNotPermitted(data, "data");
        Args.nullNotPermitted(writer, "writer");
        List<Comparable<?>> columnKeys = data.getColumnKeys();
        List<Comparable<?>> rowKeys = data.getRowKeys();
        writer.write("{");
        if (!columnKeys.isEmpty()) {
            writer.write("\"columnKeys\": [");
            boolean first = true;
            for (Comparable<?> columnKey : columnKeys) {
                if (!first) {
                    writer.write(", ");
                } else {
                    first = false;
                }
                writer.write(JSONValue.toJSONString(columnKey.toString()));
            }
            writer.write("]");
        }
        if (!rowKeys.isEmpty()) {
            writer.write(", \"rows\": [");
            boolean firstRow = true;
            for (Comparable<?> rowKey : rowKeys) {   
                if (!firstRow) {
                    writer.write(", [");
                } else {
                    writer.write("[");
                    firstRow = false;
                }
                // write the row data 
                writer.write(JSONValue.toJSONString(rowKey.toString()));
                writer.write(", [");
                boolean first = true;
                for (Comparable<?> columnKey : columnKeys) {
                    if (!first) {
                        writer.write(", ");
                    } else {
                        first = false;
                    }
                    writer.write(JSONValue.toJSONString(data.getValue(rowKey, 
                            columnKey)));
                }
                writer.write("]]");
            }
            writer.write("]");
        }
        writer.write("}");    
    }
```

---

## Rank #6 — Stage-1 Pair #30 (`same_class`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.998350** (`prob_ab=0.998058`, `prob_ba=0.998641`) |
| `prob_diff` | `0.000583` |
| `semantic_sim` (Stage-1) | `0.7762` |
| `token_jaccard` (Type-2) | `0.4121` |
| `token_seq_ratio` (Type-2) | `0.4270` |
| `scope` | `same_class` |
| `return_type` | `Range` |

### Metode A — `DatasetUtils.iterateRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:907-965` (`56` baris efektif)
- **Signature**: `public static <R extends Comparable<R>, C extends Comparable<C>> Range iterateRangeBounds(CategoryDataset<R, C> dataset, boolean includeInterval)`

```java
    public static <R extends Comparable<R>, C extends Comparable<C>> Range 
            iterateRangeBounds(CategoryDataset<R, C> dataset,
            boolean includeInterval) {
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int rowCount = dataset.getRowCount();
        int columnCount = dataset.getColumnCount();
        if (includeInterval && dataset instanceof IntervalCategoryDataset) {
            // handle the special case where the dataset has y-intervals that
            // we want to measure
            @SuppressWarnings("unchecked")
            IntervalCategoryDataset<R, C> icd = (IntervalCategoryDataset) dataset;
            Number value, lvalue, uvalue;
            for (int row = 0; row < rowCount; row++) {
                for (int column = 0; column < columnCount; column++) {
                    value = icd.getValue(row, column);
                    double v;
                    if ((value != null)
                            && !Double.isNaN(v = value.doubleValue())) {
                        minimum = Math.min(v, minimum);
                        maximum = Math.max(v, maximum);
                    }
                    lvalue = icd.getStartValue(row, column);
                    if (lvalue != null
                            && !Double.isNaN(v = lvalue.doubleValue())) {
                        minimum = Math.min(v, minimum);
                        maximum = Math.max(v, maximum);
                    }
                    uvalue = icd.getEndValue(row, column);
                    if (uvalue != null
                            && !Double.isNaN(v = uvalue.doubleValue())) {
                        minimum = Math.min(v, minimum);
                        maximum = Math.max(v, maximum);
                    }
                }
            }
        }
        else {
            // handle the standard case (plain CategoryDataset)
            for (int row = 0; row < rowCount; row++) {
                for (int column = 0; column < columnCount; column++) {
                    Number value = dataset.getValue(row, column);
                    if (value != null) {
                        double v = value.doubleValue();
                        if (!Double.isNaN(v)) {
                            minimum = Math.min(minimum, v);
                            maximum = Math.max(maximum, v);
                        }
                    }
                }
            }
        }
        if (minimum == Double.POSITIVE_INFINITY) {
            return null;
        }
        else {
            return new Range(minimum, maximum);
        }
    }
```

### Metode B — `DatasetUtils.findCumulativeRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:2262-2291` (`29` baris efektif)
- **Signature**: `public static <R extends Comparable<R>, C extends Comparable<C>> Range findCumulativeRangeBounds(CategoryDataset<R, C> dataset)`

```java
    public static <R extends Comparable<R>, C extends Comparable<C>> Range 
            findCumulativeRangeBounds(CategoryDataset<R, C> dataset) {
        Args.nullNotPermitted(dataset, "dataset");
        boolean allItemsNull = true; // we'll set this to false if there is at
                                     // least one non-null data item...
        double minimum = 0.0;
        double maximum = 0.0;
        for (int row = 0; row < dataset.getRowCount(); row++) {
            double runningTotal = 0.0;
            for (int column = 0; column <= dataset.getColumnCount() - 1;
                 column++) {
                Number n = dataset.getValue(row, column);
                if (n != null) {
                    allItemsNull = false;
                    double value = n.doubleValue();
                    if (!Double.isNaN(value)) {
                        runningTotal = runningTotal + value;
                        minimum = Math.min(minimum, runningTotal);
                        maximum = Math.max(maximum, runningTotal);
                    }
                }
            }
        }
        if (!allItemsNull) {
            return new Range(minimum, maximum);
        }
        else {
            return null;
        }
    }
```

---

## Rank #7 — Stage-1 Pair #23 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.998088** (`prob_ab=0.998472`, `prob_ba=0.997704`) |
| `prob_diff` | `0.000768` |
| `semantic_sim` (Stage-1) | `0.7926` |
| `token_jaccard` (Type-2) | `0.4384` |
| `token_seq_ratio` (Type-2) | `0.3891` |
| `scope` | `same_package` |
| `return_type` | `AxisSpace` |

### Metode A — `CategoryPlot.calculateDomainAxisSpace`
- **Lokasi**: `src/main/java/org/jfree/chart/plot/CategoryPlot.java:3087-3129` (`35` baris efektif)
- **Signature**: `protected AxisSpace calculateDomainAxisSpace(Graphics2D g2, Rectangle2D plotArea, AxisSpace space)`

```java
    protected AxisSpace calculateDomainAxisSpace(Graphics2D g2,
            Rectangle2D plotArea, AxisSpace space) {

        if (space == null) {
            space = new AxisSpace();
        }

        // reserve some space for the domain axis...
        if (this.fixedDomainAxisSpace != null) {
            if (this.orientation.isHorizontal()) {
                space.ensureAtLeast(
                    this.fixedDomainAxisSpace.getLeft(), RectangleEdge.LEFT);
                space.ensureAtLeast(this.fixedDomainAxisSpace.getRight(),
                        RectangleEdge.RIGHT);
            } else if (this.orientation.isVertical()) {
                space.ensureAtLeast(this.fixedDomainAxisSpace.getTop(),
                        RectangleEdge.TOP);
                space.ensureAtLeast(this.fixedDomainAxisSpace.getBottom(),
                        RectangleEdge.BOTTOM);
            }
        }
        else {
            // reserve space for the primary domain axis...
            RectangleEdge domainEdge = Plot.resolveDomainAxisLocation(
                    getDomainAxisLocation(), this.orientation);
            if (this.drawSharedDomainAxis) {
                space = getDomainAxis().reserveSpace(g2, this, plotArea,
                        domainEdge, space);
            }

            // reserve space for any domain axes...
            for (CategoryAxis xAxis : this.domainAxes.values()) {
                if (xAxis != null) {
                    int i = getDomainAxisIndex(xAxis);
                    RectangleEdge edge = getDomainAxisEdge(i);
                    space = xAxis.reserveSpace(g2, this, plotArea, edge, space);
                }
            }
        }

        return space;

    }
```

### Metode B — `CombinedDomainCategoryPlot.calculateAxisSpace`
- **Lokasi**: `src/main/java/org/jfree/chart/plot/CombinedDomainCategoryPlot.java:306-385` (`68` baris efektif)
- **Signature**: `@Override protected AxisSpace calculateAxisSpace(Graphics2D g2, Rectangle2D plotArea)`

```java
    @Override
    protected AxisSpace calculateAxisSpace(Graphics2D g2,
                                           Rectangle2D plotArea) {

        AxisSpace space = new AxisSpace();
        PlotOrientation orientation = getOrientation();

        // work out the space required by the domain axis...
        AxisSpace fixed = getFixedDomainAxisSpace();
        if (fixed != null) {
            if (orientation == PlotOrientation.HORIZONTAL) {
                space.setLeft(fixed.getLeft());
                space.setRight(fixed.getRight());
            }
            else if (orientation == PlotOrientation.VERTICAL) {
                space.setTop(fixed.getTop());
                space.setBottom(fixed.getBottom());
            }
        }
        else {
            CategoryAxis categoryAxis = getDomainAxis();
            RectangleEdge categoryEdge = Plot.resolveDomainAxisLocation(
                    getDomainAxisLocation(), orientation);
            if (categoryAxis != null) {
                space = categoryAxis.reserveSpace(g2, this, plotArea,
                        categoryEdge, space);
            }
            else {
                if (getDrawSharedDomainAxis()) {
                    space = getDomainAxis().reserveSpace(g2, this, plotArea,
                            categoryEdge, space);
                }
            }
        }

        Rectangle2D adjustedPlotArea = space.shrink(plotArea, null);

        // work out the maximum height or width of the non-shared axes...
        int n = this.subplots.size();
        int totalWeight = 0;
        for (int i = 0; i < n; i++) {
            CategoryPlot sub = (CategoryPlot) this.subplots.get(i);
            totalWeight += sub.getWeight();
        }
        this.subplotAreas = new Rectangle2D[n];
        double x = adjustedPlotArea.getX();
        double y = adjustedPlotArea.getY();
        double usableSize = 0.0;
        if (orientation == PlotOrientation.HORIZONTAL) {
            usableSize = adjustedPlotArea.getWidth() - this.gap * (n - 1);
        }
        else if (orientation == PlotOrientation.VERTICAL) {
            usableSize = adjustedPlotArea.getHeight() - this.gap * (n - 1);
        }

        for (int i = 0; i < n; i++) {
            CategoryPlot plot = (CategoryPlot) this.subplots.get(i);

            // calculate sub-plot area
            if (orientation == PlotOrientation.HORIZONTAL) {
                double w = usableSize * plot.getWeight() / totalWeight;
                this.subplotAreas[i] = new Rectangle2D.Double(x, y, w,
                        adjustedPlotArea.getHeight());
                x = x + w + this.gap;
            }
            else if (orientation == PlotOrientation.VERTICAL) {
                double h = usableSize * plot.getWeight() / totalWeight;
                this.subplotAreas[i] = new Rectangle2D.Double(x, y,
                        adjustedPlotArea.getWidth(), h);
                y = y + h + this.gap;
            }

            AxisSpace subSpace = plot.calculateRangeAxisSpace(g2,
                    this.subplotAreas[i], null);
            space.ensureAtLeast(subSpace);

        }

        return space;
    }
```

---

## Rank #8 — Stage-1 Pair #162 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.998088** (`prob_ab=0.998472`, `prob_ba=0.997704`) |
| `prob_diff` | `0.000768` |
| `semantic_sim` (Stage-1) | `0.6833` |
| `token_jaccard` (Type-2) | `0.4657` |
| `token_seq_ratio` (Type-2) | `0.2752` |
| `scope` | `same_package` |
| `return_type` | `AxisSpace` |

### Metode A — `CategoryPlot.calculateDomainAxisSpace`
- **Lokasi**: `src/main/java/org/jfree/chart/plot/CategoryPlot.java:3087-3129` (`35` baris efektif)
- **Signature**: `protected AxisSpace calculateDomainAxisSpace(Graphics2D g2, Rectangle2D plotArea, AxisSpace space)`

```java
    protected AxisSpace calculateDomainAxisSpace(Graphics2D g2,
            Rectangle2D plotArea, AxisSpace space) {

        if (space == null) {
            space = new AxisSpace();
        }

        // reserve some space for the domain axis...
        if (this.fixedDomainAxisSpace != null) {
            if (this.orientation.isHorizontal()) {
                space.ensureAtLeast(
                    this.fixedDomainAxisSpace.getLeft(), RectangleEdge.LEFT);
                space.ensureAtLeast(this.fixedDomainAxisSpace.getRight(),
                        RectangleEdge.RIGHT);
            } else if (this.orientation.isVertical()) {
                space.ensureAtLeast(this.fixedDomainAxisSpace.getTop(),
                        RectangleEdge.TOP);
                space.ensureAtLeast(this.fixedDomainAxisSpace.getBottom(),
                        RectangleEdge.BOTTOM);
            }
        }
        else {
            // reserve space for the primary domain axis...
            RectangleEdge domainEdge = Plot.resolveDomainAxisLocation(
                    getDomainAxisLocation(), this.orientation);
            if (this.drawSharedDomainAxis) {
                space = getDomainAxis().reserveSpace(g2, this, plotArea,
                        domainEdge, space);
            }

            // reserve space for any domain axes...
            for (CategoryAxis xAxis : this.domainAxes.values()) {
                if (xAxis != null) {
                    int i = getDomainAxisIndex(xAxis);
                    RectangleEdge edge = getDomainAxisEdge(i);
                    space = xAxis.reserveSpace(g2, this, plotArea, edge, space);
                }
            }
        }

        return space;

    }
```

### Metode B — `CombinedDomainXYPlot.calculateAxisSpace`
- **Lokasi**: `src/main/java/org/jfree/chart/plot/CombinedDomainXYPlot.java:326-398` (`61` baris efektif)
- **Signature**: `@Override protected AxisSpace calculateAxisSpace(Graphics2D g2, Rectangle2D plotArea)`

```java
    @Override
    protected AxisSpace calculateAxisSpace(Graphics2D g2,
            Rectangle2D plotArea) {

        AxisSpace space = new AxisSpace();
        PlotOrientation orientation = getOrientation();

        // work out the space required by the domain axis...
        AxisSpace fixed = getFixedDomainAxisSpace();
        if (fixed != null) {
            if (orientation == PlotOrientation.HORIZONTAL) {
                space.setLeft(fixed.getLeft());
                space.setRight(fixed.getRight());
            }
            else if (orientation == PlotOrientation.VERTICAL) {
                space.setTop(fixed.getTop());
                space.setBottom(fixed.getBottom());
            }
        }
        else {
            ValueAxis xAxis = getDomainAxis();
            RectangleEdge xEdge = Plot.resolveDomainAxisLocation(
                    getDomainAxisLocation(), orientation);
            if (xAxis != null) {
                space = xAxis.reserveSpace(g2, this, plotArea, xEdge, space);
            }
        }

        Rectangle2D adjustedPlotArea = space.shrink(plotArea, null);

        // work out the maximum height or width of the non-shared axes...
        int n = this.subplots.size();
        int totalWeight = 0;
        for (int i = 0; i < n; i++) {
            XYPlot sub = (XYPlot) this.subplots.get(i);
            totalWeight += sub.getWeight();
        }
        this.subplotAreas = new Rectangle2D[n];
        double x = adjustedPlotArea.getX();
        double y = adjustedPlotArea.getY();
        double usableSize = 0.0;
        if (orientation == PlotOrientation.HORIZONTAL) {
            usableSize = adjustedPlotArea.getWidth() - this.gap * (n - 1);
        }
        else if (orientation == PlotOrientation.VERTICAL) {
            usableSize = adjustedPlotArea.getHeight() - this.gap * (n - 1);
        }

        for (int i = 0; i < n; i++) {
            XYPlot plot = (XYPlot) this.subplots.get(i);

            // calculate sub-plot area
            if (orientation == PlotOrientation.HORIZONTAL) {
                double w = usableSize * plot.getWeight() / totalWeight;
                this.subplotAreas[i] = new Rectangle2D.Double(x, y, w,
                        adjustedPlotArea.getHeight());
                x = x + w + this.gap;
            }
            else if (orientation == PlotOrientation.VERTICAL) {
                double h = usableSize * plot.getWeight() / totalWeight;
                this.subplotAreas[i] = new Rectangle2D.Double(x, y,
                        adjustedPlotArea.getWidth(), h);
                y = y + h + this.gap;
            }

            AxisSpace subSpace = plot.calculateRangeAxisSpace(g2,
                    this.subplotAreas[i], null);
            space.ensureAtLeast(subSpace);

        }

        return space;
    }
```

---

## Rank #9 — Stage-1 Pair #115 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.997886** (`prob_ab=0.998132`, `prob_ba=0.997640`) |
| `prob_diff` | `0.000492` |
| `semantic_sim` (Stage-1) | `0.7122` |
| `token_jaccard` (Type-2) | `0.4950` |
| `token_seq_ratio` (Type-2) | `0.4133` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `JSONObject.writeJSONString`
- **Lokasi**: `src/main/java/org/jfree/data/json/impl/JSONObject.java:66-89` (`24` baris efektif)
- **Signature**: `public static void writeJSONString(Map map, Writer out) throws IOException`

```java
    public static void writeJSONString(Map map, Writer out) throws IOException {
        if (map == null) {
            out.write("null");
            return;
        }
        boolean first = true;
        Iterator iter = map.entrySet().iterator();
        out.write('{');
        while (iter.hasNext()) {
            if (first) {
                first = false;
            }
            else {
                out.write(',');
            }
            Map.Entry entry = (Map.Entry) iter.next();
            out.write('\"');
            out.write(JSONValue.escape(String.valueOf(entry.getKey())));
            out.write('\"');
            out.write(':');
            JSONValue.writeJSONString(entry.getValue(), out);
        }
        out.write('}');
    }
```

### Metode B — `JSONUtils.writeKeyedValues2D`
- **Lokasi**: `src/main/java/org/jfree/data/json/JSONUtils.java:149-197` (`48` baris efektif)
- **Signature**: `public static void writeKeyedValues2D(KeyedValues2D data, Writer writer) throws IOException`

```java
    public static void writeKeyedValues2D(KeyedValues2D data, Writer writer) 
            throws IOException {
        Args.nullNotPermitted(data, "data");
        Args.nullNotPermitted(writer, "writer");
        List<Comparable<?>> columnKeys = data.getColumnKeys();
        List<Comparable<?>> rowKeys = data.getRowKeys();
        writer.write("{");
        if (!columnKeys.isEmpty()) {
            writer.write("\"columnKeys\": [");
            boolean first = true;
            for (Comparable<?> columnKey : columnKeys) {
                if (!first) {
                    writer.write(", ");
                } else {
                    first = false;
                }
                writer.write(JSONValue.toJSONString(columnKey.toString()));
            }
            writer.write("]");
        }
        if (!rowKeys.isEmpty()) {
            writer.write(", \"rows\": [");
            boolean firstRow = true;
            for (Comparable<?> rowKey : rowKeys) {   
                if (!firstRow) {
                    writer.write(", [");
                } else {
                    writer.write("[");
                    firstRow = false;
                }
                // write the row data 
                writer.write(JSONValue.toJSONString(rowKey.toString()));
                writer.write(", [");
                boolean first = true;
                for (Comparable<?> columnKey : columnKeys) {
                    if (!first) {
                        writer.write(", ");
                    } else {
                        first = false;
                    }
                    writer.write(JSONValue.toJSONString(data.getValue(rowKey, 
                            columnKey)));
                }
                writer.write("]]");
            }
            writer.write("]");
        }
        writer.write("}");    
    }
```

---

## Rank #10 — Stage-1 Pair #393 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.997818** (`prob_ab=0.996901`, `prob_ba=0.998736`) |
| `prob_diff` | `0.001835` |
| `semantic_sim` (Stage-1) | `0.6048` |
| `token_jaccard` (Type-2) | `0.3623` |
| `token_seq_ratio` (Type-2) | `0.4255` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `EncoderUtil.writeBufferedImage`
- **Lokasi**: `src/main/java/org/jfree/chart/encoders/EncoderUtil.java:180-185` (`6` baris efektif)
- **Signature**: `public static void writeBufferedImage(BufferedImage image, String format, OutputStream outputStream, float quality, boolean encodeAlpha) throws IOException`

```java
    public static void writeBufferedImage(BufferedImage image, String format,
            OutputStream outputStream, float quality, boolean encodeAlpha)
            throws IOException {
        ImageEncoder imageEncoder = ImageEncoderFactory.newInstance(format, quality, encodeAlpha);
        imageEncoder.encode(image, outputStream);
    }
```

### Metode B — `ExportUtils.writeAsJPEG`
- **Lokasi**: `src/main/java/org/jfree/chart/util/ExportUtils.java:213-222` (`10` baris efektif)
- **Signature**: `public static void writeAsJPEG(Drawable drawable, int w, int h, File file) throws FileNotFoundException, IOException`

```java
    public static void writeAsJPEG(Drawable drawable, int w, int h, 
            File file) throws FileNotFoundException, IOException {
        BufferedImage image = new BufferedImage(w, h, 
                BufferedImage.TYPE_INT_RGB);
        Graphics2D g2 = image.createGraphics();
        drawable.draw(g2, new Rectangle(w, h));
        try (OutputStream out = new BufferedOutputStream(new FileOutputStream(file))) {
            ImageIO.write(image, "jpg", out);
        }
    }
```

---

## Rank #11 — Stage-1 Pair #308 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.997328** (`prob_ab=0.997649`, `prob_ba=0.997007`) |
| `prob_diff` | `0.000642` |
| `semantic_sim` (Stage-1) | `0.6331` |
| `token_jaccard` (Type-2) | `0.3994` |
| `token_seq_ratio` (Type-2) | `0.3846` |
| `scope` | `same_package` |
| `return_type` | `double[][]` |

### Metode A — `Regression.calculateSubMatrix`
- **Lokasi**: `src/main/java/org/jfree/data/statistics/Regression.java:323-363` (`39` baris efektif)
- **Signature**: `private static double[][] calculateSubMatrix(double[][] matrix)`

```java
    private static double[][] calculateSubMatrix(double[][] matrix){
        int equations = matrix.length;
        int coefficients = matrix[0].length;
        double[][] result = new double[equations - 1][coefficients - 1];
        for (int eq = 1; eq < equations; eq++) {
            double factor = matrix[0][0] / matrix[eq][0];
            for (int coe = 1; coe < coefficients; coe++) {
                result[eq - 1][coe -1] = matrix[0][coe] - matrix[eq][coe]
                        * factor;
            }
        }
        if (equations == 1) {
            return result;
        }
        // check for zero pivot element
        if (result[0][0] == 0) {
            boolean found = false;
            for (int i = 0; i < result.length; i ++) {
                if (result[i][0] != 0) {
                    found = true;
                    double[] temp = result[0];
                    System.arraycopy(result[i], 0, result[0], 0, 
                            result[i].length);
                    System.arraycopy(temp, 0, result[i], 0, temp.length);
                    break;
                }
            }
            if (!found) {
                //System.out.println("Equation has no solution!");
                return new double[equations - 1][coefficients - 1];
            }
        }
        double[][] subMatrix = calculateSubMatrix(result);
        for (int eq = 1; eq < equations -  1; eq++) {
            result[eq][0] = 0;
            for (int coe = 1; coe < coefficients - 1; coe++) {
                result[eq][coe] = subMatrix[eq - 1][coe - 1];
            }
        }
        return result;
    }
```

### Metode B — `Statistics.getMovingAverage`
- **Lokasi**: `src/main/java/org/jfree/data/statistics/Statistics.java:408-429` (`20` baris efektif)
- **Signature**: `public static double[][] getMovingAverage(Number[] xData, Number[] yData, int period)`

```java
    public static double[][] getMovingAverage(Number[] xData, Number[] yData,
            int period) {
        if (xData.length != yData.length) {
            throw new IllegalArgumentException("Array lengths must be equal.");
        }
        if (period > xData.length) {
            throw new IllegalArgumentException("Period can't be longer than dataset.");
        }

        double[][] result = new double[xData.length - period][2];
        for (int i = 0; i < result.length; i++) {
            result[i][0] = xData[i + period].doubleValue();
            // holds the moving average sum
            double sum = 0.0;
            for (int j = 0; j < period; j++) {
                sum += yData[i + j].doubleValue();
            }
            sum = sum / period;
            result[i][1] = sum;
        }
        return result;
    }
```

---

## Rank #12 — Stage-1 Pair #283 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.997069** (`prob_ab=0.996913`, `prob_ba=0.997226`) |
| `prob_diff` | `0.000314` |
| `semantic_sim` (Stage-1) | `0.6397` |
| `token_jaccard` (Type-2) | `0.4681` |
| `token_seq_ratio` (Type-2) | `0.2854` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `SerialUtils.writeShape`
- **Lokasi**: `src/main/java/org/jfree/chart/internal/SerialUtils.java:377-438` (`59` baris efektif)
- **Signature**: `public static void writeShape(Shape shape, ObjectOutputStream stream) throws IOException`

```java
    public static void writeShape(Shape shape, ObjectOutputStream stream)
            throws IOException {

        Args.nullNotPermitted(stream, "stream");
        if (shape != null) {
            stream.writeBoolean(false);
            if (shape instanceof Line2D) {
                final Line2D line = (Line2D) shape;
                stream.writeObject(Line2D.class);
                stream.writeDouble(line.getX1());
                stream.writeDouble(line.getY1());
                stream.writeDouble(line.getX2());
                stream.writeDouble(line.getY2());
            } else if (shape instanceof Rectangle2D) {
                final Rectangle2D rectangle = (Rectangle2D) shape;
                stream.writeObject(Rectangle2D.class);
                stream.writeDouble(rectangle.getX());
                stream.writeDouble(rectangle.getY());
                stream.writeDouble(rectangle.getWidth());
                stream.writeDouble(rectangle.getHeight());
            } else if (shape instanceof Ellipse2D) {
                final Ellipse2D ellipse = (Ellipse2D) shape;
                stream.writeObject(Ellipse2D.class);
                stream.writeDouble(ellipse.getX());
                stream.writeDouble(ellipse.getY());
                stream.writeDouble(ellipse.getWidth());
                stream.writeDouble(ellipse.getHeight());
            } else if (shape instanceof Arc2D) {
                final Arc2D arc = (Arc2D) shape;
                stream.writeObject(Arc2D.class);
                stream.writeDouble(arc.getX());
                stream.writeDouble(arc.getY());
                stream.writeDouble(arc.getWidth());
                stream.writeDouble(arc.getHeight());
                stream.writeDouble(arc.getAngleStart());
                stream.writeDouble(arc.getAngleExtent());
                stream.writeInt(arc.getArcType());
            } else if (shape instanceof GeneralPath) {
                stream.writeObject(GeneralPath.class);
                final PathIterator pi = shape.getPathIterator(null);
                final float[] args = new float[6];
                stream.writeBoolean(pi.isDone());
                while (!pi.isDone()) {
                    final int type = pi.currentSegment(args);
                    stream.writeInt(type);
                    // TODO: could write this to only stream the values
                    // required for the segment type
                    for (int i = 0; i < 6; i++) {
                        stream.writeFloat(args[i]);
                    }
                    stream.writeInt(pi.getWindingRule());
                    pi.next();
                    stream.writeBoolean(pi.isDone());
                }
            } else {
                stream.writeObject(shape.getClass());
                stream.writeObject(shape);
            }
        } else {
            stream.writeBoolean(true);
        }
    }
```

### Metode B — `JSONUtils.writeKeyedValues2D`
- **Lokasi**: `src/main/java/org/jfree/data/json/JSONUtils.java:149-197` (`48` baris efektif)
- **Signature**: `public static void writeKeyedValues2D(KeyedValues2D data, Writer writer) throws IOException`

```java
    public static void writeKeyedValues2D(KeyedValues2D data, Writer writer) 
            throws IOException {
        Args.nullNotPermitted(data, "data");
        Args.nullNotPermitted(writer, "writer");
        List<Comparable<?>> columnKeys = data.getColumnKeys();
        List<Comparable<?>> rowKeys = data.getRowKeys();
        writer.write("{");
        if (!columnKeys.isEmpty()) {
            writer.write("\"columnKeys\": [");
            boolean first = true;
            for (Comparable<?> columnKey : columnKeys) {
                if (!first) {
                    writer.write(", ");
                } else {
                    first = false;
                }
                writer.write(JSONValue.toJSONString(columnKey.toString()));
            }
            writer.write("]");
        }
        if (!rowKeys.isEmpty()) {
            writer.write(", \"rows\": [");
            boolean firstRow = true;
            for (Comparable<?> rowKey : rowKeys) {   
                if (!firstRow) {
                    writer.write(", [");
                } else {
                    writer.write("[");
                    firstRow = false;
                }
                // write the row data 
                writer.write(JSONValue.toJSONString(rowKey.toString()));
                writer.write(", [");
                boolean first = true;
                for (Comparable<?> columnKey : columnKeys) {
                    if (!first) {
                        writer.write(", ");
                    } else {
                        first = false;
                    }
                    writer.write(JSONValue.toJSONString(data.getValue(rowKey, 
                            columnKey)));
                }
                writer.write("]]");
            }
            writer.write("]");
        }
        writer.write("}");    
    }
```

---

## Rank #13 — Stage-1 Pair #315 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.996810** (`prob_ab=0.995752`, `prob_ba=0.997868`) |
| `prob_diff` | `0.002116` |
| `semantic_sim` (Stage-1) | `0.6301` |
| `token_jaccard` (Type-2) | `0.3579` |
| `token_seq_ratio` (Type-2) | `0.4845` |
| `scope` | `cross_package` |
| `return_type` | `Range` |

### Metode A — `DatasetUtils.iterateZBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:1306-1355` (`46` baris efektif)
- **Signature**: `public static <S extends Comparable<S>> Range iterateZBounds( XYZDataset<S> dataset, boolean includeInterval)`

```java
    public static <S extends Comparable<S>> Range iterateZBounds(
            XYZDataset<S> dataset, boolean includeInterval) {
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int seriesCount = dataset.getSeriesCount();

        if (includeInterval && dataset instanceof IntervalXYZDataset) {
            @SuppressWarnings("unchecked")
            IntervalXYZDataset<S> intervalDataset = (IntervalXYZDataset) dataset;
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    // first apply the z-value itself
                    double value = dataset.getZValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                    
                    Number start = intervalDataset.getStartZValue(series, item);
                    if (start != null && !Double.isNaN(start.doubleValue())) {
                        minimum = Math.min(minimum, start.doubleValue());
                        maximum = Math.max(maximum, start.doubleValue());                        
                    }
                    Number end = intervalDataset.getEndZValue(series, item);
                    if (end != null && !Double.isNaN(end.doubleValue())) {
                        minimum = Math.min(minimum, end.doubleValue());
                        maximum = Math.max(maximum, end.doubleValue());                        
                    }
                }
            }            
        } else {
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    double value = dataset.getZValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                }
            }
        }

        if (minimum == Double.POSITIVE_INFINITY) {
            return null;
        } else {
            return new Range(minimum, maximum);
        }
    }
```

### Metode B — `XYSeriesCollection.getRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/xy/XYSeriesCollection.java:621-643` (`23` baris efektif)
- **Signature**: `@Override public Range getRangeBounds(boolean includeInterval)`

```java
    @Override
    public Range getRangeBounds(boolean includeInterval) {
        double lower = Double.POSITIVE_INFINITY;
        double upper = Double.NEGATIVE_INFINITY;
        int seriesCount = getSeriesCount();
        for (int s = 0; s < seriesCount; s++) {
            XYSeries<S> series = getSeries(s);
            double minY = series.getMinY();
            if (!Double.isNaN(minY)) {
                lower = Math.min(lower, minY);
            }
            double maxY = series.getMaxY();
            if (!Double.isNaN(maxY)) {
                upper = Math.max(upper, maxY);
            }
        }
        if (lower > upper) {
            return null;
        }
        else {
            return new Range(lower, upper);
        }
    }
```

---

## Rank #14 — Stage-1 Pair #29 (`same_class`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.996742** (`prob_ab=0.995735`, `prob_ba=0.997748`) |
| `prob_diff` | `0.002013` |
| `semantic_sim` (Stage-1) | `0.7766` |
| `token_jaccard` (Type-2) | `0.4895` |
| `token_seq_ratio` (Type-2) | `0.4359` |
| `scope` | `same_class` |
| `return_type` | `Range` |

### Metode A — `DatasetUtils.iterateZBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:1306-1355` (`46` baris efektif)
- **Signature**: `public static <S extends Comparable<S>> Range iterateZBounds( XYZDataset<S> dataset, boolean includeInterval)`

```java
    public static <S extends Comparable<S>> Range iterateZBounds(
            XYZDataset<S> dataset, boolean includeInterval) {
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int seriesCount = dataset.getSeriesCount();

        if (includeInterval && dataset instanceof IntervalXYZDataset) {
            @SuppressWarnings("unchecked")
            IntervalXYZDataset<S> intervalDataset = (IntervalXYZDataset) dataset;
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    // first apply the z-value itself
                    double value = dataset.getZValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                    
                    Number start = intervalDataset.getStartZValue(series, item);
                    if (start != null && !Double.isNaN(start.doubleValue())) {
                        minimum = Math.min(minimum, start.doubleValue());
                        maximum = Math.max(maximum, start.doubleValue());                        
                    }
                    Number end = intervalDataset.getEndZValue(series, item);
                    if (end != null && !Double.isNaN(end.doubleValue())) {
                        minimum = Math.min(minimum, end.doubleValue());
                        maximum = Math.max(maximum, end.doubleValue());                        
                    }
                }
            }            
        } else {
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    double value = dataset.getZValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                }
            }
        }

        if (minimum == Double.POSITIVE_INFINITY) {
            return null;
        } else {
            return new Range(minimum, maximum);
        }
    }
```

### Metode B — `DatasetUtils.findStackedRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:1978-2010` (`31` baris efektif)
- **Signature**: `public static <R extends Comparable<R>, C extends Comparable<C>> Range findStackedRangeBounds(CategoryDataset<R, C> dataset, double base)`

```java
    public static <R extends Comparable<R>, C extends Comparable<C>> Range 
            findStackedRangeBounds(CategoryDataset<R, C> dataset, double base) {
        Args.nullNotPermitted(dataset, "dataset");
        Range result = null;
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int categoryCount = dataset.getColumnCount();
        for (int item = 0; item < categoryCount; item++) {
            double positive = base;
            double negative = base;
            int seriesCount = dataset.getRowCount();
            for (int series = 0; series < seriesCount; series++) {
                Number number = dataset.getValue(series, item);
                if (number != null) {
                    double value = number.doubleValue();
                    if (value > 0.0) {
                        positive = positive + value;
                    }
                    if (value < 0.0) {
                        negative = negative + value;
                        // '+', remember value is negative
                    }
                }
            }
            minimum = Math.min(minimum, negative);
            maximum = Math.max(maximum, positive);
        }
        if (minimum <= maximum) {
            result = new Range(minimum, maximum);
        }
        return result;

    }
```

---

## Rank #15 — Stage-1 Pair #117 (`same_class`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.996596** (`prob_ab=0.995479`, `prob_ba=0.997713`) |
| `prob_diff` | `0.002234` |
| `semantic_sim` (Stage-1) | `0.7118` |
| `token_jaccard` (Type-2) | `0.3361` |
| `token_seq_ratio` (Type-2) | `0.3478` |
| `scope` | `same_class` |
| `return_type` | `Range` |

### Metode A — `DatasetUtils.iterateRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:1147-1215` (`64` baris efektif)
- **Signature**: `public static <S extends Comparable<S>> Range iterateRangeBounds( XYDataset<S> dataset, boolean includeInterval)`

```java
    public static <S extends Comparable<S>> Range iterateRangeBounds(
            XYDataset<S> dataset, boolean includeInterval) {
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int seriesCount = dataset.getSeriesCount();

        // handle three cases by dataset type
        if (includeInterval && dataset instanceof IntervalXYDataset) {
            // handle special case of IntervalXYDataset
            @SuppressWarnings("unchecked")
            IntervalXYDataset<S> ixyd = (IntervalXYDataset) dataset;
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    double value = ixyd.getYValue(series, item);
                    double lvalue = ixyd.getStartYValue(series, item);
                    double uvalue = ixyd.getEndYValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                    if (!Double.isNaN(lvalue)) {
                        minimum = Math.min(minimum, lvalue);
                        maximum = Math.max(maximum, lvalue);
                    }
                    if (!Double.isNaN(uvalue)) {
                        minimum = Math.min(minimum, uvalue);
                        maximum = Math.max(maximum, uvalue);
                    }
                }
            }
        }
        else if (includeInterval && dataset instanceof OHLCDataset) {
            // handle special case of OHLCDataset
            OHLCDataset ohlc = (OHLCDataset) dataset;
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    double lvalue = ohlc.getLowValue(series, item);
                    double uvalue = ohlc.getHighValue(series, item);
                    if (!Double.isNaN(lvalue)) {
                        minimum = Math.min(minimum, lvalue);
                    }
                    if (!Double.isNaN(uvalue)) {
                        maximum = Math.max(maximum, uvalue);
                    }
                }
            }
        }
        else {
            // standard case - plain XYDataset
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    double value = dataset.getYValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                }
            }
        }
        if (minimum == Double.POSITIVE_INFINITY) {
            return null;
        }
        else {
            return new Range(minimum, maximum);
        }
    }
```

### Metode B — `DatasetUtils.findStackedRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:2188-2221` (`34` baris efektif)
- **Signature**: `public static <S extends Comparable<S>> Range findStackedRangeBounds( TableXYDataset<S> dataset, double base)`

```java
    public static <S extends Comparable<S>> Range findStackedRangeBounds(
            TableXYDataset<S> dataset, double base) {
        Args.nullNotPermitted(dataset, "dataset");
        double minimum = base;
        double maximum = base;
        for (int itemNo = 0; itemNo < dataset.getItemCount(); itemNo++) {
            double positive = base;
            double negative = base;
            int seriesCount = dataset.getSeriesCount();
            for (int seriesNo = 0; seriesNo < seriesCount; seriesNo++) {
                double y = dataset.getYValue(seriesNo, itemNo);
                if (!Double.isNaN(y)) {
                    if (y > 0.0) {
                        positive += y;
                    }
                    else {
                        negative += y;
                    }
                }
            }
            if (positive > maximum) {
                maximum = positive;
            }
            if (negative < minimum) {
                minimum = negative;
            }
        }
        if (minimum <= maximum) {
            return new Range(minimum, maximum);
        }
        else {
            return null;
        }
    }
```

---

## Rank #16 — Stage-1 Pair #89 (`same_class`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.995686** (`prob_ab=0.995435`, `prob_ba=0.995938`) |
| `prob_diff` | `0.000503` |
| `semantic_sim` (Stage-1) | `0.7302` |
| `token_jaccard` (Type-2) | `0.3258` |
| `token_seq_ratio` (Type-2) | `0.4915` |
| `scope` | `same_class` |
| `return_type` | `Shape` |

### Metode A — `ShapeUtils.createDiagonalCross`
- **Lokasi**: `src/main/java/org/jfree/chart/internal/ShapeUtils.java:269-285` (`17` baris efektif)
- **Signature**: `public static Shape createDiagonalCross(float l, float t)`

```java
    public static Shape createDiagonalCross(float l, float t) {
        final GeneralPath p0 = new GeneralPath();
        p0.moveTo(-l - t, -l + t);
        p0.lineTo(-l + t, -l - t);
        p0.lineTo(0.0f, -t * SQRT2);
        p0.lineTo(l - t, -l - t);
        p0.lineTo(l + t, -l + t);
        p0.lineTo(t * SQRT2, 0.0f);
        p0.lineTo(l + t, l - t);
        p0.lineTo(l - t, l + t);
        p0.lineTo(0.0f, t * SQRT2);
        p0.lineTo(-l + t, l + t);
        p0.lineTo(-l - t, l - t);
        p0.lineTo(-t * SQRT2, 0.0f);
        p0.closePath();
        return p0;
    }
```

### Metode B — `ShapeUtils.createDiamond`
- **Lokasi**: `src/main/java/org/jfree/chart/internal/ShapeUtils.java:320-328` (`9` baris efektif)
- **Signature**: `public static Shape createDiamond(float s)`

```java
    public static Shape createDiamond(float s) {
        final GeneralPath p0 = new GeneralPath();
        p0.moveTo(0.0f, -s);
        p0.lineTo(s, 0.0f);
        p0.lineTo(0.0f, s);
        p0.lineTo(-s, 0.0f);
        p0.closePath();
        return p0;
    }
```

---

## Rank #17 — Stage-1 Pair #114 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.995101** (`prob_ab=0.995514`, `prob_ba=0.994688`) |
| `prob_diff` | `0.000826` |
| `semantic_sim` (Stage-1) | `0.7124` |
| `token_jaccard` (Type-2) | `0.4333` |
| `token_seq_ratio` (Type-2) | `0.4436` |
| `scope` | `cross_package` |
| `return_type` | `Range` |

### Metode A — `WaterfallBarRenderer.findRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/category/WaterfallBarRenderer.java:234-271` (`34` baris efektif)
- **Signature**: `@Override public Range findRangeBounds(CategoryDataset dataset)`

```java
    @Override
    public Range findRangeBounds(CategoryDataset dataset) {
        if (dataset == null) {
            return null;
        }
        boolean allItemsNull = true; // we'll set this to false if there is at
                                     // least one non-null data item...
        double minimum = 0.0;
        double maximum = 0.0;
        int columnCount = dataset.getColumnCount();
        for (int row = 0; row < dataset.getRowCount(); row++) {
            double runningTotal = 0.0;
            for (int column = 0; column <= columnCount - 1; column++) {
                Number n = dataset.getValue(row, column);
                if (n != null) {
                    allItemsNull = false;
                    double value = n.doubleValue();
                    if (column == columnCount - 1) {
                        // treat the last column value as an absolute
                        runningTotal = value;
                    }
                    else {
                        runningTotal = runningTotal + value;
                    }
                    minimum = Math.min(minimum, runningTotal);
                    maximum = Math.max(maximum, runningTotal);
                }
            }

        }
        if (!allItemsNull) {
            return new Range(minimum, maximum);
        }
        else {
            return null;
        }

    }
```

### Metode B — `DatasetUtils.iterateZBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:1306-1355` (`46` baris efektif)
- **Signature**: `public static <S extends Comparable<S>> Range iterateZBounds( XYZDataset<S> dataset, boolean includeInterval)`

```java
    public static <S extends Comparable<S>> Range iterateZBounds(
            XYZDataset<S> dataset, boolean includeInterval) {
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int seriesCount = dataset.getSeriesCount();

        if (includeInterval && dataset instanceof IntervalXYZDataset) {
            @SuppressWarnings("unchecked")
            IntervalXYZDataset<S> intervalDataset = (IntervalXYZDataset) dataset;
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    // first apply the z-value itself
                    double value = dataset.getZValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                    
                    Number start = intervalDataset.getStartZValue(series, item);
                    if (start != null && !Double.isNaN(start.doubleValue())) {
                        minimum = Math.min(minimum, start.doubleValue());
                        maximum = Math.max(maximum, start.doubleValue());                        
                    }
                    Number end = intervalDataset.getEndZValue(series, item);
                    if (end != null && !Double.isNaN(end.doubleValue())) {
                        minimum = Math.min(minimum, end.doubleValue());
                        maximum = Math.max(maximum, end.doubleValue());                        
                    }
                }
            }            
        } else {
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    double value = dataset.getZValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                }
            }
        }

        if (minimum == Double.POSITIVE_INFINITY) {
            return null;
        } else {
            return new Range(minimum, maximum);
        }
    }
```

---

## Rank #18 — Stage-1 Pair #34 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.995049** (`prob_ab=0.994890`, `prob_ba=0.995208`) |
| `prob_diff` | `0.000318` |
| `semantic_sim` (Stage-1) | `0.7739` |
| `token_jaccard` (Type-2) | `0.3429` |
| `token_seq_ratio` (Type-2) | `0.3769` |
| `scope` | `cross_package` |
| `return_type` | `Range` |

### Metode A — `WaterfallBarRenderer.findRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/category/WaterfallBarRenderer.java:234-271` (`34` baris efektif)
- **Signature**: `@Override public Range findRangeBounds(CategoryDataset dataset)`

```java
    @Override
    public Range findRangeBounds(CategoryDataset dataset) {
        if (dataset == null) {
            return null;
        }
        boolean allItemsNull = true; // we'll set this to false if there is at
                                     // least one non-null data item...
        double minimum = 0.0;
        double maximum = 0.0;
        int columnCount = dataset.getColumnCount();
        for (int row = 0; row < dataset.getRowCount(); row++) {
            double runningTotal = 0.0;
            for (int column = 0; column <= columnCount - 1; column++) {
                Number n = dataset.getValue(row, column);
                if (n != null) {
                    allItemsNull = false;
                    double value = n.doubleValue();
                    if (column == columnCount - 1) {
                        // treat the last column value as an absolute
                        runningTotal = value;
                    }
                    else {
                        runningTotal = runningTotal + value;
                    }
                    minimum = Math.min(minimum, runningTotal);
                    maximum = Math.max(maximum, runningTotal);
                }
            }

        }
        if (!allItemsNull) {
            return new Range(minimum, maximum);
        }
        else {
            return null;
        }

    }
```

### Metode B — `DatasetUtils.iterateRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:1147-1215` (`64` baris efektif)
- **Signature**: `public static <S extends Comparable<S>> Range iterateRangeBounds( XYDataset<S> dataset, boolean includeInterval)`

```java
    public static <S extends Comparable<S>> Range iterateRangeBounds(
            XYDataset<S> dataset, boolean includeInterval) {
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int seriesCount = dataset.getSeriesCount();

        // handle three cases by dataset type
        if (includeInterval && dataset instanceof IntervalXYDataset) {
            // handle special case of IntervalXYDataset
            @SuppressWarnings("unchecked")
            IntervalXYDataset<S> ixyd = (IntervalXYDataset) dataset;
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    double value = ixyd.getYValue(series, item);
                    double lvalue = ixyd.getStartYValue(series, item);
                    double uvalue = ixyd.getEndYValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                    if (!Double.isNaN(lvalue)) {
                        minimum = Math.min(minimum, lvalue);
                        maximum = Math.max(maximum, lvalue);
                    }
                    if (!Double.isNaN(uvalue)) {
                        minimum = Math.min(minimum, uvalue);
                        maximum = Math.max(maximum, uvalue);
                    }
                }
            }
        }
        else if (includeInterval && dataset instanceof OHLCDataset) {
            // handle special case of OHLCDataset
            OHLCDataset ohlc = (OHLCDataset) dataset;
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    double lvalue = ohlc.getLowValue(series, item);
                    double uvalue = ohlc.getHighValue(series, item);
                    if (!Double.isNaN(lvalue)) {
                        minimum = Math.min(minimum, lvalue);
                    }
                    if (!Double.isNaN(uvalue)) {
                        maximum = Math.max(maximum, uvalue);
                    }
                }
            }
        }
        else {
            // standard case - plain XYDataset
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    double value = dataset.getYValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                }
            }
        }
        if (minimum == Double.POSITIVE_INFINITY) {
            return null;
        }
        else {
            return new Range(minimum, maximum);
        }
    }
```

---

## Rank #19 — Stage-1 Pair #39 (`same_class`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.994779** (`prob_ab=0.992975`, `prob_ba=0.996584`) |
| `prob_diff` | `0.003609` |
| `semantic_sim` (Stage-1) | `0.7708` |
| `token_jaccard` (Type-2) | `0.3750` |
| `token_seq_ratio` (Type-2) | `0.3939` |
| `scope` | `same_class` |
| `return_type` | `Shape` |

### Metode A — `ShapeUtils.createRegularCross`
- **Lokasi**: `src/main/java/org/jfree/chart/internal/ShapeUtils.java:295-311` (`17` baris efektif)
- **Signature**: `public static Shape createRegularCross(float l, float t)`

```java
    public static Shape createRegularCross(float l, float t) {
        final GeneralPath p0 = new GeneralPath();
        p0.moveTo(-l, t);
        p0.lineTo(-t, t);
        p0.lineTo(-t, l);
        p0.lineTo(t, l);
        p0.lineTo(t, t);
        p0.lineTo(l, t);
        p0.lineTo(l, -t);
        p0.lineTo(t, -t);
        p0.lineTo(t, -l);
        p0.lineTo(-t, -l);
        p0.lineTo(-t, -t);
        p0.lineTo(-l, -t);
        p0.closePath();
        return p0;
    }
```

### Metode B — `ShapeUtils.createDiamond`
- **Lokasi**: `src/main/java/org/jfree/chart/internal/ShapeUtils.java:320-328` (`9` baris efektif)
- **Signature**: `public static Shape createDiamond(float s)`

```java
    public static Shape createDiamond(float s) {
        final GeneralPath p0 = new GeneralPath();
        p0.moveTo(0.0f, -s);
        p0.lineTo(s, 0.0f);
        p0.lineTo(0.0f, s);
        p0.lineTo(-s, 0.0f);
        p0.closePath();
        return p0;
    }
```

---

## Rank #20 — Stage-1 Pair #398 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.994536** (`prob_ab=0.993002`, `prob_ba=0.996070`) |
| `prob_diff` | `0.003068` |
| `semantic_sim` (Stage-1) | `0.6018` |
| `token_jaccard` (Type-2) | `0.4702` |
| `token_seq_ratio` (Type-2) | `0.4344` |
| `scope` | `cross_package` |
| `return_type` | `Range` |

### Metode A — `VectorRenderer.findRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/VectorRenderer.java:145-189` (`45` baris efektif)
- **Signature**: `@Override public Range findRangeBounds(XYDataset dataset)`

```java
    @Override
    public Range findRangeBounds(XYDataset dataset) {
        Args.nullNotPermitted(dataset, "dataset");
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int seriesCount = dataset.getSeriesCount();
        double lvalue;
        double uvalue;
        if (dataset instanceof VectorXYDataset) {
            VectorXYDataset vdataset = (VectorXYDataset) dataset;
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    double delta = vdataset.getVectorYValue(series, item);
                    if (delta < 0.0) {
                        uvalue = vdataset.getYValue(series, item);
                        lvalue = uvalue + delta;
                    }
                    else {
                        lvalue = vdataset.getYValue(series, item);
                        uvalue = lvalue + delta;
                    }
                    minimum = Math.min(minimum, lvalue);
                    maximum = Math.max(maximum, uvalue);
                }
            }
        }
        else {
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    lvalue = dataset.getYValue(series, item);
                    uvalue = lvalue;
                    minimum = Math.min(minimum, lvalue);
                    maximum = Math.max(maximum, uvalue);
                }
            }
        }
        if (minimum > maximum) {
            return null;
        }
        else {
            return new Range(minimum, maximum);
        }
    }
```

### Metode B — `XYSeriesCollection.getRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/xy/XYSeriesCollection.java:621-643` (`23` baris efektif)
- **Signature**: `@Override public Range getRangeBounds(boolean includeInterval)`

```java
    @Override
    public Range getRangeBounds(boolean includeInterval) {
        double lower = Double.POSITIVE_INFINITY;
        double upper = Double.NEGATIVE_INFINITY;
        int seriesCount = getSeriesCount();
        for (int s = 0; s < seriesCount; s++) {
            XYSeries<S> series = getSeries(s);
            double minY = series.getMinY();
            if (!Double.isNaN(minY)) {
                lower = Math.min(lower, minY);
            }
            double maxY = series.getMaxY();
            if (!Double.isNaN(maxY)) {
                upper = Math.max(upper, maxY);
            }
        }
        if (lower > upper) {
            return null;
        }
        else {
            return new Range(lower, upper);
        }
    }
```

---

## Rank #21 — Stage-1 Pair #134 (`same_class`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.993949** (`prob_ab=0.994488`, `prob_ba=0.993410`) |
| `prob_diff` | `0.001078` |
| `semantic_sim` (Stage-1) | `0.6996` |
| `token_jaccard` (Type-2) | `0.4208` |
| `token_seq_ratio` (Type-2) | `0.4899` |
| `scope` | `same_class` |
| `return_type` | `Range` |

### Metode A — `DatasetUtils.iterateZBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:1306-1355` (`46` baris efektif)
- **Signature**: `public static <S extends Comparable<S>> Range iterateZBounds( XYZDataset<S> dataset, boolean includeInterval)`

```java
    public static <S extends Comparable<S>> Range iterateZBounds(
            XYZDataset<S> dataset, boolean includeInterval) {
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int seriesCount = dataset.getSeriesCount();

        if (includeInterval && dataset instanceof IntervalXYZDataset) {
            @SuppressWarnings("unchecked")
            IntervalXYZDataset<S> intervalDataset = (IntervalXYZDataset) dataset;
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    // first apply the z-value itself
                    double value = dataset.getZValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                    
                    Number start = intervalDataset.getStartZValue(series, item);
                    if (start != null && !Double.isNaN(start.doubleValue())) {
                        minimum = Math.min(minimum, start.doubleValue());
                        maximum = Math.max(maximum, start.doubleValue());                        
                    }
                    Number end = intervalDataset.getEndZValue(series, item);
                    if (end != null && !Double.isNaN(end.doubleValue())) {
                        minimum = Math.min(minimum, end.doubleValue());
                        maximum = Math.max(maximum, end.doubleValue());                        
                    }
                }
            }            
        } else {
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    double value = dataset.getZValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                }
            }
        }

        if (minimum == Double.POSITIVE_INFINITY) {
            return null;
        } else {
            return new Range(minimum, maximum);
        }
    }
```

### Metode B — `DatasetUtils.findCumulativeRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:2262-2291` (`29` baris efektif)
- **Signature**: `public static <R extends Comparable<R>, C extends Comparable<C>> Range findCumulativeRangeBounds(CategoryDataset<R, C> dataset)`

```java
    public static <R extends Comparable<R>, C extends Comparable<C>> Range 
            findCumulativeRangeBounds(CategoryDataset<R, C> dataset) {
        Args.nullNotPermitted(dataset, "dataset");
        boolean allItemsNull = true; // we'll set this to false if there is at
                                     // least one non-null data item...
        double minimum = 0.0;
        double maximum = 0.0;
        for (int row = 0; row < dataset.getRowCount(); row++) {
            double runningTotal = 0.0;
            for (int column = 0; column <= dataset.getColumnCount() - 1;
                 column++) {
                Number n = dataset.getValue(row, column);
                if (n != null) {
                    allItemsNull = false;
                    double value = n.doubleValue();
                    if (!Double.isNaN(value)) {
                        runningTotal = runningTotal + value;
                        minimum = Math.min(minimum, runningTotal);
                        maximum = Math.max(maximum, runningTotal);
                    }
                }
            }
        }
        if (!allItemsNull) {
            return new Range(minimum, maximum);
        }
        else {
            return null;
        }
    }
```

---

## Rank #22 — Stage-1 Pair #142 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.993938** (`prob_ab=0.993281`, `prob_ba=0.994594`) |
| `prob_diff` | `0.001313` |
| `semantic_sim` (Stage-1) | `0.6963` |
| `token_jaccard` (Type-2) | `0.4439` |
| `token_seq_ratio` (Type-2) | `0.4704` |
| `scope` | `cross_package` |
| `return_type` | `Range` |

### Metode A — `WaterfallBarRenderer.findRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/category/WaterfallBarRenderer.java:234-271` (`34` baris efektif)
- **Signature**: `@Override public Range findRangeBounds(CategoryDataset dataset)`

```java
    @Override
    public Range findRangeBounds(CategoryDataset dataset) {
        if (dataset == null) {
            return null;
        }
        boolean allItemsNull = true; // we'll set this to false if there is at
                                     // least one non-null data item...
        double minimum = 0.0;
        double maximum = 0.0;
        int columnCount = dataset.getColumnCount();
        for (int row = 0; row < dataset.getRowCount(); row++) {
            double runningTotal = 0.0;
            for (int column = 0; column <= columnCount - 1; column++) {
                Number n = dataset.getValue(row, column);
                if (n != null) {
                    allItemsNull = false;
                    double value = n.doubleValue();
                    if (column == columnCount - 1) {
                        // treat the last column value as an absolute
                        runningTotal = value;
                    }
                    else {
                        runningTotal = runningTotal + value;
                    }
                    minimum = Math.min(minimum, runningTotal);
                    maximum = Math.max(maximum, runningTotal);
                }
            }

        }
        if (!allItemsNull) {
            return new Range(minimum, maximum);
        }
        else {
            return null;
        }

    }
```

### Metode B — `DatasetUtils.iterateDomainBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:670-720` (`51` baris efektif)
- **Signature**: `public static <S extends Comparable<S>> Range iterateDomainBounds( XYDataset<S> dataset, boolean includeInterval)`

```java
    public static <S extends Comparable<S>> Range iterateDomainBounds(
            XYDataset<S> dataset, boolean includeInterval) {
        Args.nullNotPermitted(dataset, "dataset");
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int seriesCount = dataset.getSeriesCount();
        double lvalue, uvalue;
        if (includeInterval && dataset instanceof IntervalXYDataset) {
            @SuppressWarnings("unchecked")
            IntervalXYDataset<S> intervalXYData = (IntervalXYDataset) dataset;
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    double value = intervalXYData.getXValue(series, item);
                    lvalue = intervalXYData.getStartXValue(series, item);
                    uvalue = intervalXYData.getEndXValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                    if (!Double.isNaN(lvalue)) {
                        minimum = Math.min(minimum, lvalue);
                        maximum = Math.max(maximum, lvalue);
                    }
                    if (!Double.isNaN(uvalue)) {
                        minimum = Math.min(minimum, uvalue);
                        maximum = Math.max(maximum, uvalue);
                    }
                }
            }
        }
        else {
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    lvalue = dataset.getXValue(series, item);
                    uvalue = lvalue;
                    if (!Double.isNaN(lvalue)) {
                        minimum = Math.min(minimum, lvalue);
                        maximum = Math.max(maximum, uvalue);
                    }
                }
            }
        }
        if (minimum > maximum) {
            return null;
        }
        else {
            return new Range(minimum, maximum);
        }
    }
```

---

## Rank #23 — Stage-1 Pair #132 (`same_class`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.993843** (`prob_ab=0.990750`, `prob_ba=0.996937`) |
| `prob_diff` | `0.006187` |
| `semantic_sim` (Stage-1) | `0.7003` |
| `token_jaccard` (Type-2) | `0.4070` |
| `token_seq_ratio` (Type-2) | `0.3179` |
| `scope` | `same_class` |
| `return_type` | `Range` |

### Metode A — `DatasetUtils.iterateRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:907-965` (`56` baris efektif)
- **Signature**: `public static <R extends Comparable<R>, C extends Comparable<C>> Range iterateRangeBounds(CategoryDataset<R, C> dataset, boolean includeInterval)`

```java
    public static <R extends Comparable<R>, C extends Comparable<C>> Range 
            iterateRangeBounds(CategoryDataset<R, C> dataset,
            boolean includeInterval) {
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int rowCount = dataset.getRowCount();
        int columnCount = dataset.getColumnCount();
        if (includeInterval && dataset instanceof IntervalCategoryDataset) {
            // handle the special case where the dataset has y-intervals that
            // we want to measure
            @SuppressWarnings("unchecked")
            IntervalCategoryDataset<R, C> icd = (IntervalCategoryDataset) dataset;
            Number value, lvalue, uvalue;
            for (int row = 0; row < rowCount; row++) {
                for (int column = 0; column < columnCount; column++) {
                    value = icd.getValue(row, column);
                    double v;
                    if ((value != null)
                            && !Double.isNaN(v = value.doubleValue())) {
                        minimum = Math.min(v, minimum);
                        maximum = Math.max(v, maximum);
                    }
                    lvalue = icd.getStartValue(row, column);
                    if (lvalue != null
                            && !Double.isNaN(v = lvalue.doubleValue())) {
                        minimum = Math.min(v, minimum);
                        maximum = Math.max(v, maximum);
                    }
                    uvalue = icd.getEndValue(row, column);
                    if (uvalue != null
                            && !Double.isNaN(v = uvalue.doubleValue())) {
                        minimum = Math.min(v, minimum);
                        maximum = Math.max(v, maximum);
                    }
                }
            }
        }
        else {
            // handle the standard case (plain CategoryDataset)
            for (int row = 0; row < rowCount; row++) {
                for (int column = 0; column < columnCount; column++) {
                    Number value = dataset.getValue(row, column);
                    if (value != null) {
                        double v = value.doubleValue();
                        if (!Double.isNaN(v)) {
                            minimum = Math.min(minimum, v);
                            maximum = Math.max(maximum, v);
                        }
                    }
                }
            }
        }
        if (minimum == Double.POSITIVE_INFINITY) {
            return null;
        }
        else {
            return new Range(minimum, maximum);
        }
    }
```

### Metode B — `DatasetUtils.findStackedRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:2188-2221` (`34` baris efektif)
- **Signature**: `public static <S extends Comparable<S>> Range findStackedRangeBounds( TableXYDataset<S> dataset, double base)`

```java
    public static <S extends Comparable<S>> Range findStackedRangeBounds(
            TableXYDataset<S> dataset, double base) {
        Args.nullNotPermitted(dataset, "dataset");
        double minimum = base;
        double maximum = base;
        for (int itemNo = 0; itemNo < dataset.getItemCount(); itemNo++) {
            double positive = base;
            double negative = base;
            int seriesCount = dataset.getSeriesCount();
            for (int seriesNo = 0; seriesNo < seriesCount; seriesNo++) {
                double y = dataset.getYValue(seriesNo, itemNo);
                if (!Double.isNaN(y)) {
                    if (y > 0.0) {
                        positive += y;
                    }
                    else {
                        negative += y;
                    }
                }
            }
            if (positive > maximum) {
                maximum = positive;
            }
            if (negative < minimum) {
                minimum = negative;
            }
        }
        if (minimum <= maximum) {
            return new Range(minimum, maximum);
        }
        else {
            return null;
        }
    }
```

---

## Rank #24 — Stage-1 Pair #100 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.993462** (`prob_ab=0.990892`, `prob_ba=0.996031`) |
| `prob_diff` | `0.005139` |
| `semantic_sim` (Stage-1) | `0.7217` |
| `token_jaccard` (Type-2) | `0.4750` |
| `token_seq_ratio` (Type-2) | `0.4271` |
| `scope` | `same_package` |
| `return_type` | `void` |

### Metode A — `LayeredBarRenderer.calculateBarWidth`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/category/LayeredBarRenderer.java:121-157` (`32` baris efektif)
- **Signature**: `@Override protected void calculateBarWidth(CategoryPlot plot, Rectangle2D dataArea, int rendererIndex, CategoryItemRendererState state)`

```java
    @Override
    protected void calculateBarWidth(CategoryPlot plot, Rectangle2D dataArea,
            int rendererIndex, CategoryItemRendererState state) {

        // calculate the bar width - this calculation differs from the
        // BarRenderer calculation because the bars are layered on top of one
        // another, so there is effectively only one bar per category for
        // the purpose of the bar width calculation
        CategoryAxis domainAxis = getDomainAxis(plot, rendererIndex);
        CategoryDataset dataset = plot.getDataset(rendererIndex);
        if (dataset != null) {
            int columns = dataset.getColumnCount();
            int rows = dataset.getRowCount();
            double space = 0.0;
            PlotOrientation orientation = plot.getOrientation();
            if (orientation == PlotOrientation.HORIZONTAL) {
                space = dataArea.getHeight();
            }
            else if (orientation == PlotOrientation.VERTICAL) {
                space = dataArea.getWidth();
            }
            double maxWidth = space * getMaximumBarWidth();
            double categoryMargin = 0.0;
            if (columns > 1) {
                categoryMargin = domainAxis.getCategoryMargin();
            }
            double used = space * (1 - domainAxis.getLowerMargin()
                - domainAxis.getUpperMargin() - categoryMargin);
            if ((rows * columns) > 0) {
                state.setBarWidth(Math.min(used / (dataset.getColumnCount()),
                        maxWidth));
            }
            else {
                state.setBarWidth(Math.min(used, maxWidth));
            }
        }
    }
```

### Metode B — `ScatterRenderer.drawItem`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/category/ScatterRenderer.java:375-444` (`63` baris efektif)
- **Signature**: `@Override public void drawItem(Graphics2D g2, CategoryItemRendererState state, Rectangle2D dataArea, CategoryPlot plot, CategoryAxis domainAxis, ValueAxis rangeAxis, CategoryDataset dataset, int row, int column, int pass)`

```java
    @Override
    public void drawItem(Graphics2D g2, CategoryItemRendererState state,
            Rectangle2D dataArea, CategoryPlot plot, CategoryAxis domainAxis,
            ValueAxis rangeAxis, CategoryDataset dataset, int row, int column,
            int pass) {

        // do nothing if item is not visible
        if (!getItemVisible(row, column)) {
            return;
        }
        int visibleRow = state.getVisibleSeriesIndex(row);
        if (visibleRow < 0) {
            return;
        }
        int visibleRowCount = state.getVisibleSeriesCount();

        PlotOrientation orientation = plot.getOrientation();

        MultiValueCategoryDataset d = (MultiValueCategoryDataset) dataset;
        List values = d.getValues(row, column);
        if (values == null) {
            return;
        }
        int valueCount = values.size();
        for (int i = 0; i < valueCount; i++) {
            // current data point...
            double x1;
            if (this.useSeriesOffset) {
                x1 = domainAxis.getCategorySeriesMiddle(column, 
                        dataset.getColumnCount(), visibleRow, visibleRowCount,
                        this.itemMargin, dataArea, plot.getDomainAxisEdge());
            }
            else {
                x1 = domainAxis.getCategoryMiddle(column, getColumnCount(),
                        dataArea, plot.getDomainAxisEdge());
            }
            Number n = (Number) values.get(i);
            double value = n.doubleValue();
            double y1 = rangeAxis.valueToJava2D(value, dataArea,
                    plot.getRangeAxisEdge());

            Shape shape = getItemShape(row, column);
            if (orientation == PlotOrientation.HORIZONTAL) {
                shape = ShapeUtils.createTranslatedShape(shape, y1, x1);
            }
            else if (orientation == PlotOrientation.VERTICAL) {
                shape = ShapeUtils.createTranslatedShape(shape, x1, y1);
            }
            if (getItemShapeFilled(row, column)) {
                if (this.useFillPaint) {
                    g2.setPaint(getItemFillPaint(row, column));
                }
                else {
                    g2.setPaint(getItemPaint(row, column));
                }
                g2.fill(shape);
            }
            if (this.drawOutlines) {
                if (this.useOutlinePaint) {
                    g2.setPaint(getItemOutlinePaint(row, column));
                }
                else {
                    g2.setPaint(getItemPaint(row, column));
                }
                g2.setStroke(getItemOutlineStroke(row, column));
                g2.draw(shape);
            }
        }

    }
```

---

## Rank #25 — Stage-1 Pair #141 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.992666** (`prob_ab=0.991084`, `prob_ba=0.994247`) |
| `prob_diff` | `0.003164` |
| `semantic_sim` (Stage-1) | `0.6964` |
| `token_jaccard` (Type-2) | `0.4903` |
| `token_seq_ratio` (Type-2) | `0.2692` |
| `scope` | `cross_package` |
| `return_type` | `Range` |

### Metode A — `DatasetUtils.findStackedRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:1978-2010` (`31` baris efektif)
- **Signature**: `public static <R extends Comparable<R>, C extends Comparable<C>> Range findStackedRangeBounds(CategoryDataset<R, C> dataset, double base)`

```java
    public static <R extends Comparable<R>, C extends Comparable<C>> Range 
            findStackedRangeBounds(CategoryDataset<R, C> dataset, double base) {
        Args.nullNotPermitted(dataset, "dataset");
        Range result = null;
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int categoryCount = dataset.getColumnCount();
        for (int item = 0; item < categoryCount; item++) {
            double positive = base;
            double negative = base;
            int seriesCount = dataset.getRowCount();
            for (int series = 0; series < seriesCount; series++) {
                Number number = dataset.getValue(series, item);
                if (number != null) {
                    double value = number.doubleValue();
                    if (value > 0.0) {
                        positive = positive + value;
                    }
                    if (value < 0.0) {
                        negative = negative + value;
                        // '+', remember value is negative
                    }
                }
            }
            minimum = Math.min(minimum, negative);
            maximum = Math.max(maximum, positive);
        }
        if (minimum <= maximum) {
            result = new Range(minimum, maximum);
        }
        return result;

    }
```

### Metode B — `TimePeriodValuesCollection.getDomainBounds`
- **Lokasi**: `src/main/java/org/jfree/data/time/TimePeriodValuesCollection.java:369-413` (`45` baris efektif)
- **Signature**: `@Override public Range getDomainBounds(boolean includeInterval)`

```java
    @Override
    public Range getDomainBounds(boolean includeInterval) {
        Range result = null;
        Range temp = null;
        for (TimePeriodValues<S> series : this.data) {
            int count = series.getItemCount();
            if (count > 0) {
                TimePeriod start = series.getTimePeriod(
                        series.getMinStartIndex());
                TimePeriod end = series.getTimePeriod(series.getMaxEndIndex());
                if (!includeInterval) {
                    if (this.xPosition == TimePeriodAnchor.START) {
                        TimePeriod maxStart = series.getTimePeriod(
                                series.getMaxStartIndex());
                        temp = new Range(start.getStart().getTime(),
                                maxStart.getStart().getTime());
                    }
                    else if (this.xPosition == TimePeriodAnchor.MIDDLE) {
                        TimePeriod minMiddle = series.getTimePeriod(
                                series.getMinMiddleIndex());
                        long s1 = minMiddle.getStart().getTime();
                        long e1 = minMiddle.getEnd().getTime();
                        TimePeriod maxMiddle = series.getTimePeriod(
                                series.getMaxMiddleIndex());
                        long s2 = maxMiddle.getStart().getTime();
                        long e2 = maxMiddle.getEnd().getTime();
                        temp = new Range(s1 + (e1 - s1) / 2.0,
                                s2 + (e2 - s2) / 2.0);
                    }
                    else if (this.xPosition == TimePeriodAnchor.END) {
                        TimePeriod minEnd = series.getTimePeriod(
                                series.getMinEndIndex());
                        temp = new Range(minEnd.getEnd().getTime(),
                                end.getEnd().getTime());
                    }
                }
                else {
                    temp = new Range(start.getStart().getTime(),
                            end.getEnd().getTime());
                }
                result = Range.combine(result, temp);
            }
        }
        return result;
    }
```

---

## Rank #26 — Stage-1 Pair #343 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.992536** (`prob_ab=0.991522`, `prob_ba=0.993549`) |
| `prob_diff` | `0.002028` |
| `semantic_sim` (Stage-1) | `0.6226` |
| `token_jaccard` (Type-2) | `0.4956` |
| `token_seq_ratio` (Type-2) | `0.4142` |
| `scope` | `same_package` |
| `return_type` | `double` |

### Metode A — `CategoryAxis.calculateCategorySize`
- **Lokasi**: `src/main/java/org/jfree/chart/axis/CategoryAxis.java:746-767` (`21` baris efektif)
- **Signature**: `protected double calculateCategorySize(int categoryCount, Rectangle2D area, RectangleEdge edge)`

```java
    protected double calculateCategorySize(int categoryCount, Rectangle2D area,
            RectangleEdge edge) {
        double result;
        double available = 0.0;

        if ((edge == RectangleEdge.TOP) || (edge == RectangleEdge.BOTTOM)) {
            available = area.getWidth();
        }
        else if ((edge == RectangleEdge.LEFT)
                || (edge == RectangleEdge.RIGHT)) {
            available = area.getHeight();
        }
        if (categoryCount > 1) {
            result = available * (1 - getLowerMargin() - getUpperMargin()
                     - getCategoryMargin());
            result = result / categoryCount;
        }
        else {
            result = available * (1 - getLowerMargin() - getUpperMargin());
        }
        return result;
    }
```

### Metode B — `PeriodAxis.valueToJava2D`
- **Lokasi**: `src/main/java/org/jfree/chart/axis/PeriodAxis.java:939-972` (`32` baris efektif)
- **Signature**: `@Override public double valueToJava2D(double value, Rectangle2D area, RectangleEdge edge)`

```java
    @Override
    public double valueToJava2D(double value, Rectangle2D area,
            RectangleEdge edge) {

        double result = Double.NaN;
        double axisMin = this.first.getFirstMillisecond();
        double axisMax = this.last.getLastMillisecond();
        if (RectangleEdge.isTopOrBottom(edge)) {
            double minX = area.getX();
            double maxX = area.getMaxX();
            if (isInverted()) {
                result = maxX + ((value - axisMin) / (axisMax - axisMin))
                         * (minX - maxX);
            }
            else {
                result = minX + ((value - axisMin) / (axisMax - axisMin))
                         * (maxX - minX);
            }
        }
        else if (RectangleEdge.isLeftOrRight(edge)) {
            double minY = area.getMinY();
            double maxY = area.getMaxY();
            if (isInverted()) {
                result = minY + (((value - axisMin) / (axisMax - axisMin))
                         * (maxY - minY));
            }
            else {
                result = maxY - (((value - axisMin) / (axisMax - axisMin))
                         * (maxY - minY));
            }
        }
        return result;

    }
```

---

## Rank #27 — Stage-1 Pair #280 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.992209** (`prob_ab=0.991322`, `prob_ba=0.993096`) |
| `prob_diff` | `0.001774` |
| `semantic_sim` (Stage-1) | `0.6403` |
| `token_jaccard` (Type-2) | `0.3543` |
| `token_seq_ratio` (Type-2) | `0.2533` |
| `scope` | `same_package` |
| `return_type` | `Size2D` |

### Metode A — `BorderArrangement.arrangeRR`
- **Lokasi**: `src/main/java/org/jfree/chart/block/BorderArrangement.java:330-401` (`70` baris efektif)
- **Signature**: `protected Size2D arrangeRR(BlockContainer container, Range widthRange, Range heightRange, Graphics2D g2)`

```java
    protected Size2D arrangeRR(BlockContainer container,
                               Range widthRange, Range heightRange,
                               Graphics2D g2) {
        double[] w = new double[5];
        double[] h = new double[5];
        if (this.topBlock != null) {
            RectangleConstraint c1 = new RectangleConstraint(widthRange,
                    heightRange);
            Size2D size = this.topBlock.arrange(g2, c1);
            w[0] = size.width;
            h[0] = size.height;
        }
        if (this.bottomBlock != null) {
            Range heightRange2 = Range.shift(heightRange, -h[0], false);
            RectangleConstraint c2 = new RectangleConstraint(widthRange,
                    heightRange2);
            Size2D size = this.bottomBlock.arrange(g2, c2);
            w[1] = size.width;
            h[1] = size.height;
        }
        Range heightRange3 = Range.shift(heightRange, -(h[0] + h[1]));
        if (this.leftBlock != null) {
            RectangleConstraint c3 = new RectangleConstraint(widthRange,
                    heightRange3);
            Size2D size = this.leftBlock.arrange(g2, c3);
            w[2] = size.width;
            h[2] = size.height;
        }
        Range widthRange2 = Range.shift(widthRange, -w[2], false);
        if (this.rightBlock != null) {
            RectangleConstraint c4 = new RectangleConstraint(widthRange2,
                    heightRange3);
            Size2D size = this.rightBlock.arrange(g2, c4);
            w[3] = size.width;
            h[3] = size.height;
        }

        h[2] = Math.max(h[2], h[3]);
        h[3] = h[2];
        Range widthRange3 = Range.shift(widthRange, -(w[2] + w[3]), false);
        if (this.centerBlock != null) {
            RectangleConstraint c5 = new RectangleConstraint(widthRange3,
                    heightRange3);
            Size2D size = this.centerBlock.arrange(g2, c5);
            w[4] = size.width;
            h[4] = size.height;
        }
        double width = Math.max(w[0], Math.max(w[1], w[2] + w[4] + w[3]));
        double height = h[0] + h[1] + Math.max(h[2], Math.max(h[3], h[4]));
        if (this.topBlock != null) {
            this.topBlock.setBounds(new Rectangle2D.Double(0.0, 0.0, width,
                    h[0]));
        }
        if (this.bottomBlock != null) {
            this.bottomBlock.setBounds(new Rectangle2D.Double(0.0,
                    height - h[1], width, h[1]));
        }
        if (this.leftBlock != null) {
            this.leftBlock.setBounds(new Rectangle2D.Double(0.0, h[0], w[2],
                    h[2]));
        }
        if (this.rightBlock != null) {
            this.rightBlock.setBounds(new Rectangle2D.Double(width - w[3],
                    h[0], w[3], h[3]));
        }

        if (this.centerBlock != null) {
            this.centerBlock.setBounds(new Rectangle2D.Double(w[2], h[0],
                    width - w[2] - w[3], height - h[0] - h[1]));
        }
        return new Size2D(width, height);
    }
```

### Metode B — `FlowArrangement.arrangeNN`
- **Lokasi**: `src/main/java/org/jfree/chart/block/FlowArrangement.java:348-385` (`35` baris efektif)
- **Signature**: `protected Size2D arrangeNN(BlockContainer container, Graphics2D g2)`

```java
    protected Size2D arrangeNN(BlockContainer container, Graphics2D g2) {
        double x = 0.0;
        double width = 0.0;
        double maxHeight = 0.0;
        List<Block> blocks = container.getBlocks();
        int blockCount = blocks.size();
        if (blockCount > 0) {
            Size2D[] sizes = new Size2D[blocks.size()];
            for (int i = 0; i < blocks.size(); i++) {
                Block block = blocks.get(i);
                sizes[i] = block.arrange(g2, RectangleConstraint.NONE);
                width = width + sizes[i].getWidth();
                maxHeight = Math.max(sizes[i].height, maxHeight);
                block.setBounds(
                    new Rectangle2D.Double(
                        x, 0.0, sizes[i].width, sizes[i].height
                    )
                );
                x = x + sizes[i].width + this.horizontalGap;
            }
            if (blockCount > 1) {
                width = width + this.horizontalGap * (blockCount - 1);
            }
            if (this.verticalAlignment != VerticalAlignment.TOP) {
                for (int i = 0; i < blocks.size(); i++) {
                    //Block b = (Block) blocks.get(i);
                    if (this.verticalAlignment == VerticalAlignment.CENTER) {
                        //TODO: shift block down by half
                    }
                    else if (this.verticalAlignment
                            == VerticalAlignment.BOTTOM) {
                        //TODO: shift block down to bottom
                    }
                }
            }
        }
        return new Size2D(width, maxHeight);
    }
```

---

## Rank #28 — Stage-1 Pair #306 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.991277** (`prob_ab=0.989119`, `prob_ba=0.993436`) |
| `prob_diff` | `0.004317` |
| `semantic_sim` (Stage-1) | `0.6336` |
| `token_jaccard` (Type-2) | `0.3543` |
| `token_seq_ratio` (Type-2) | `0.2760` |
| `scope` | `same_package` |
| `return_type` | `Size2D` |

### Metode A — `BorderArrangement.arrangeRR`
- **Lokasi**: `src/main/java/org/jfree/chart/block/BorderArrangement.java:330-401` (`70` baris efektif)
- **Signature**: `protected Size2D arrangeRR(BlockContainer container, Range widthRange, Range heightRange, Graphics2D g2)`

```java
    protected Size2D arrangeRR(BlockContainer container,
                               Range widthRange, Range heightRange,
                               Graphics2D g2) {
        double[] w = new double[5];
        double[] h = new double[5];
        if (this.topBlock != null) {
            RectangleConstraint c1 = new RectangleConstraint(widthRange,
                    heightRange);
            Size2D size = this.topBlock.arrange(g2, c1);
            w[0] = size.width;
            h[0] = size.height;
        }
        if (this.bottomBlock != null) {
            Range heightRange2 = Range.shift(heightRange, -h[0], false);
            RectangleConstraint c2 = new RectangleConstraint(widthRange,
                    heightRange2);
            Size2D size = this.bottomBlock.arrange(g2, c2);
            w[1] = size.width;
            h[1] = size.height;
        }
        Range heightRange3 = Range.shift(heightRange, -(h[0] + h[1]));
        if (this.leftBlock != null) {
            RectangleConstraint c3 = new RectangleConstraint(widthRange,
                    heightRange3);
            Size2D size = this.leftBlock.arrange(g2, c3);
            w[2] = size.width;
            h[2] = size.height;
        }
        Range widthRange2 = Range.shift(widthRange, -w[2], false);
        if (this.rightBlock != null) {
            RectangleConstraint c4 = new RectangleConstraint(widthRange2,
                    heightRange3);
            Size2D size = this.rightBlock.arrange(g2, c4);
            w[3] = size.width;
            h[3] = size.height;
        }

        h[2] = Math.max(h[2], h[3]);
        h[3] = h[2];
        Range widthRange3 = Range.shift(widthRange, -(w[2] + w[3]), false);
        if (this.centerBlock != null) {
            RectangleConstraint c5 = new RectangleConstraint(widthRange3,
                    heightRange3);
            Size2D size = this.centerBlock.arrange(g2, c5);
            w[4] = size.width;
            h[4] = size.height;
        }
        double width = Math.max(w[0], Math.max(w[1], w[2] + w[4] + w[3]));
        double height = h[0] + h[1] + Math.max(h[2], Math.max(h[3], h[4]));
        if (this.topBlock != null) {
            this.topBlock.setBounds(new Rectangle2D.Double(0.0, 0.0, width,
                    h[0]));
        }
        if (this.bottomBlock != null) {
            this.bottomBlock.setBounds(new Rectangle2D.Double(0.0,
                    height - h[1], width, h[1]));
        }
        if (this.leftBlock != null) {
            this.leftBlock.setBounds(new Rectangle2D.Double(0.0, h[0], w[2],
                    h[2]));
        }
        if (this.rightBlock != null) {
            this.rightBlock.setBounds(new Rectangle2D.Double(width - w[3],
                    h[0], w[3], h[3]));
        }

        if (this.centerBlock != null) {
            this.centerBlock.setBounds(new Rectangle2D.Double(w[2], h[0],
                    width - w[2] - w[3], height - h[0] - h[1]));
        }
        return new Size2D(width, height);
    }
```

### Metode B — `ColumnArrangement.arrangeNN`
- **Lokasi**: `src/main/java/org/jfree/chart/block/ColumnArrangement.java:304-342` (`36` baris efektif)
- **Signature**: `protected Size2D arrangeNN(BlockContainer container, Graphics2D g2)`

```java
    protected Size2D arrangeNN(BlockContainer container, Graphics2D g2) {
        double y = 0.0;
        double height = 0.0;
        double maxWidth = 0.0;
        List<Block> blocks = container.getBlocks();
        int blockCount = blocks.size();
        if (blockCount > 0) {
            Size2D[] sizes = new Size2D[blocks.size()];
            for (int i = 0; i < blocks.size(); i++) {
                Block block = blocks.get(i);
                sizes[i] = block.arrange(g2, RectangleConstraint.NONE);
                height = height + sizes[i].getHeight();
                maxWidth = Math.max(sizes[i].width, maxWidth);
                block.setBounds(
                    new Rectangle2D.Double(
                        0.0, y, sizes[i].width, sizes[i].height
                    )
                );
                y = y + sizes[i].height + this.verticalGap;
            }
            if (blockCount > 1) {
                height = height + this.verticalGap * (blockCount - 1);
            }
            if (this.horizontalAlignment != HorizontalAlignment.LEFT) {
                for (int i = 0; i < blocks.size(); i++) {
                    //Block b = (Block) blocks.get(i);
                    if (this.horizontalAlignment
                            == HorizontalAlignment.CENTER) {
                        //TODO: shift block right by half
                    }
                    else if (this.horizontalAlignment
                            == HorizontalAlignment.RIGHT) {
                        //TODO: shift block over to right
                    }
                }
            }
        }
        return new Size2D(maxWidth, height);
    }
```

---

## Rank #29 — Stage-1 Pair #163 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.991059** (`prob_ab=0.994940`, `prob_ba=0.987179`) |
| `prob_diff` | `0.007761` |
| `semantic_sim` (Stage-1) | `0.6830` |
| `token_jaccard` (Type-2) | `0.4082` |
| `token_seq_ratio` (Type-2) | `0.2667` |
| `scope` | `same_package` |
| `return_type` | `void` |

### Metode A — `CategoryStepRenderer.drawItem`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/category/CategoryStepRenderer.java:259-335` (`61` baris efektif)
- **Signature**: `@Override public void drawItem(Graphics2D g2, CategoryItemRendererState state, Rectangle2D dataArea, CategoryPlot plot, CategoryAxis domainAxis, ValueAxis rangeAxis, CategoryDataset dataset, int row, int column, int pass)`

```java
    @Override
    public void drawItem(Graphics2D g2, CategoryItemRendererState state,
            Rectangle2D dataArea, CategoryPlot plot, CategoryAxis domainAxis,
            ValueAxis rangeAxis, CategoryDataset dataset, int row,
            int column, int pass) {

        // do nothing if item is not visible
        if (!getItemVisible(row, column)) {
            return;
        }

        Number value = dataset.getValue(row, column);
        if (value == null) {
            return;
        }
        PlotOrientation orientation = plot.getOrientation();

        // current data point...
        double x1s = domainAxis.getCategoryStart(column, getColumnCount(),
                dataArea, plot.getDomainAxisEdge());
        double x1 = domainAxis.getCategoryMiddle(column, getColumnCount(),
                dataArea, plot.getDomainAxisEdge());
        double x1e = 2 * x1 - x1s; // or: x1s + 2*(x1-x1s)
        double y1 = rangeAxis.valueToJava2D(value.doubleValue(), dataArea,
                plot.getRangeAxisEdge());
        g2.setPaint(getItemPaint(row, column));
        g2.setStroke(getItemStroke(row, column));

        if (column != 0) {
            Number previousValue = dataset.getValue(row, column - 1);
            if (previousValue != null) {
                // previous data point...
                double previous = previousValue.doubleValue();
                double x0s = domainAxis.getCategoryStart(column - 1,
                        getColumnCount(), dataArea, plot.getDomainAxisEdge());
                double x0 = domainAxis.getCategoryMiddle(column - 1,
                        getColumnCount(), dataArea, plot.getDomainAxisEdge());
                double x0e = 2 * x0 - x0s; // or: x0s + 2*(x0-x0s)
                double y0 = rangeAxis.valueToJava2D(previous, dataArea,
                        plot.getRangeAxisEdge());
                if (getStagger()) {
                    int xStagger = row * STAGGER_WIDTH;
                    if (xStagger > (x1s - x0e)) {
                        xStagger = (int) (x1s - x0e);
                    }
                    x1s = x0e + xStagger;
                }
                drawLine(g2, (State) state, orientation, x0e, y0, x1s, y0);
                // extend x0's flat bar

                drawLine(g2, (State) state, orientation, x1s, y0, x1s, y1);
                // upright bar
           }
       }
       drawLine(g2, (State) state, orientation, x1s, y1, x1e, y1);
       // x1's flat bar

       // draw the item labels if there are any...
       if (isItemLabelVisible(row, column)) {
            drawItemLabel(g2, orientation, dataset, row, column, x1, y1,
                    (value.doubleValue() < 0.0));
       }

       // add an item entity, if this information is being collected
       EntityCollection entities = state.getEntityCollection();
       if (entities != null) {
           Rectangle2D hotspot = new Rectangle2D.Double();
           if (orientation == PlotOrientation.VERTICAL) {
               hotspot.setRect(x1s, y1, x1e - x1s, 4.0);
           }
           else {
               hotspot.setRect(y1 - 2.0, x1s, 4.0, x1e - x1s);
           }
           addItemEntity(entities, dataset, row, column, hotspot);
       }

    }
```

### Metode B — `LayeredBarRenderer.calculateBarWidth`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/category/LayeredBarRenderer.java:121-157` (`32` baris efektif)
- **Signature**: `@Override protected void calculateBarWidth(CategoryPlot plot, Rectangle2D dataArea, int rendererIndex, CategoryItemRendererState state)`

```java
    @Override
    protected void calculateBarWidth(CategoryPlot plot, Rectangle2D dataArea,
            int rendererIndex, CategoryItemRendererState state) {

        // calculate the bar width - this calculation differs from the
        // BarRenderer calculation because the bars are layered on top of one
        // another, so there is effectively only one bar per category for
        // the purpose of the bar width calculation
        CategoryAxis domainAxis = getDomainAxis(plot, rendererIndex);
        CategoryDataset dataset = plot.getDataset(rendererIndex);
        if (dataset != null) {
            int columns = dataset.getColumnCount();
            int rows = dataset.getRowCount();
            double space = 0.0;
            PlotOrientation orientation = plot.getOrientation();
            if (orientation == PlotOrientation.HORIZONTAL) {
                space = dataArea.getHeight();
            }
            else if (orientation == PlotOrientation.VERTICAL) {
                space = dataArea.getWidth();
            }
            double maxWidth = space * getMaximumBarWidth();
            double categoryMargin = 0.0;
            if (columns > 1) {
                categoryMargin = domainAxis.getCategoryMargin();
            }
            double used = space * (1 - domainAxis.getLowerMargin()
                - domainAxis.getUpperMargin() - categoryMargin);
            if ((rows * columns) > 0) {
                state.setBarWidth(Math.min(used / (dataset.getColumnCount()),
                        maxWidth));
            }
            else {
                state.setBarWidth(Math.min(used, maxWidth));
            }
        }
    }
```

---

## Rank #30 — Stage-1 Pair #349 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.990680** (`prob_ab=0.989531`, `prob_ba=0.991828`) |
| `prob_diff` | `0.002297` |
| `semantic_sim` (Stage-1) | `0.6197` |
| `token_jaccard` (Type-2) | `0.3891` |
| `token_seq_ratio` (Type-2) | `0.2028` |
| `scope` | `same_package` |
| `return_type` | `Size2D` |

### Metode A — `BorderArrangement.arrangeRR`
- **Lokasi**: `src/main/java/org/jfree/chart/block/BorderArrangement.java:330-401` (`70` baris efektif)
- **Signature**: `protected Size2D arrangeRR(BlockContainer container, Range widthRange, Range heightRange, Graphics2D g2)`

```java
    protected Size2D arrangeRR(BlockContainer container,
                               Range widthRange, Range heightRange,
                               Graphics2D g2) {
        double[] w = new double[5];
        double[] h = new double[5];
        if (this.topBlock != null) {
            RectangleConstraint c1 = new RectangleConstraint(widthRange,
                    heightRange);
            Size2D size = this.topBlock.arrange(g2, c1);
            w[0] = size.width;
            h[0] = size.height;
        }
        if (this.bottomBlock != null) {
            Range heightRange2 = Range.shift(heightRange, -h[0], false);
            RectangleConstraint c2 = new RectangleConstraint(widthRange,
                    heightRange2);
            Size2D size = this.bottomBlock.arrange(g2, c2);
            w[1] = size.width;
            h[1] = size.height;
        }
        Range heightRange3 = Range.shift(heightRange, -(h[0] + h[1]));
        if (this.leftBlock != null) {
            RectangleConstraint c3 = new RectangleConstraint(widthRange,
                    heightRange3);
            Size2D size = this.leftBlock.arrange(g2, c3);
            w[2] = size.width;
            h[2] = size.height;
        }
        Range widthRange2 = Range.shift(widthRange, -w[2], false);
        if (this.rightBlock != null) {
            RectangleConstraint c4 = new RectangleConstraint(widthRange2,
                    heightRange3);
            Size2D size = this.rightBlock.arrange(g2, c4);
            w[3] = size.width;
            h[3] = size.height;
        }

        h[2] = Math.max(h[2], h[3]);
        h[3] = h[2];
        Range widthRange3 = Range.shift(widthRange, -(w[2] + w[3]), false);
        if (this.centerBlock != null) {
            RectangleConstraint c5 = new RectangleConstraint(widthRange3,
                    heightRange3);
            Size2D size = this.centerBlock.arrange(g2, c5);
            w[4] = size.width;
            h[4] = size.height;
        }
        double width = Math.max(w[0], Math.max(w[1], w[2] + w[4] + w[3]));
        double height = h[0] + h[1] + Math.max(h[2], Math.max(h[3], h[4]));
        if (this.topBlock != null) {
            this.topBlock.setBounds(new Rectangle2D.Double(0.0, 0.0, width,
                    h[0]));
        }
        if (this.bottomBlock != null) {
            this.bottomBlock.setBounds(new Rectangle2D.Double(0.0,
                    height - h[1], width, h[1]));
        }
        if (this.leftBlock != null) {
            this.leftBlock.setBounds(new Rectangle2D.Double(0.0, h[0], w[2],
                    h[2]));
        }
        if (this.rightBlock != null) {
            this.rightBlock.setBounds(new Rectangle2D.Double(width - w[3],
                    h[0], w[3], h[3]));
        }

        if (this.centerBlock != null) {
            this.centerBlock.setBounds(new Rectangle2D.Double(w[2], h[0],
                    width - w[2] - w[3], height - h[0] - h[1]));
        }
        return new Size2D(width, height);
    }
```

### Metode B — `FlowArrangement.arrangeFN`
- **Lokasi**: `src/main/java/org/jfree/chart/block/FlowArrangement.java:169-217` (`45` baris efektif)
- **Signature**: `protected Size2D arrangeFN(BlockContainer container, Graphics2D g2, RectangleConstraint constraint)`

```java
    protected Size2D arrangeFN(BlockContainer container, Graphics2D g2,
                               RectangleConstraint constraint) {

        List<Block> blocks = container.getBlocks();
        double width = constraint.getWidth();

        double x = 0.0;
        double y = 0.0;
        double maxHeight = 0.0;
        List<Block> itemsInRow = new ArrayList<>();
        for (Block block : blocks) {
            Size2D size = block.arrange(g2, RectangleConstraint.NONE);
            if (x + size.width <= width) {
                itemsInRow.add(block);
                block.setBounds(
                    new Rectangle2D.Double(x, y, size.width, size.height)
                );
                x = x + size.width + this.horizontalGap;
                maxHeight = Math.max(maxHeight, size.height);
            }
            else {
                if (itemsInRow.isEmpty()) {
                    // place in this row (truncated) anyway
                    block.setBounds(
                        new Rectangle2D.Double(
                            x, y, Math.min(size.width, width - x), size.height
                        )
                    );
                    x = 0.0;
                    y = y + size.height + this.verticalGap;
                }
                else {
                    // start new row
                    itemsInRow.clear();
                    x = 0.0;
                    y = y + maxHeight + this.verticalGap;
                    maxHeight = size.height;
                    block.setBounds(
                        new Rectangle2D.Double(
                            x, y, Math.min(size.width, width), size.height
                        )
                    );
                    x = size.width + this.horizontalGap;
                    itemsInRow.add(block);
                }
            }
        }
        return new Size2D(constraint.getWidth(), y + maxHeight);
    }
```

---

## Rank #31 — Stage-1 Pair #387 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.990168** (`prob_ab=0.991844`, `prob_ba=0.988492`) |
| `prob_diff` | `0.003352` |
| `semantic_sim` (Stage-1) | `0.6071` |
| `token_jaccard` (Type-2) | `0.4402` |
| `token_seq_ratio` (Type-2) | `0.2768` |
| `scope` | `same_package` |
| `return_type` | `Size2D` |

### Metode A — `BorderArrangement.arrangeNN`
- **Lokasi**: `src/main/java/org/jfree/chart/block/BorderArrangement.java:175-234` (`57` baris efektif)
- **Signature**: `protected Size2D arrangeNN(BlockContainer container, Graphics2D g2)`

```java
    protected Size2D arrangeNN(BlockContainer container, Graphics2D g2) {
        double[] w = new double[5];
        double[] h = new double[5];
        if (this.topBlock != null) {
            Size2D size = this.topBlock.arrange(g2, RectangleConstraint.NONE);
            w[0] = size.width;
            h[0] = size.height;
        }
        if (this.bottomBlock != null) {
            Size2D size = this.bottomBlock.arrange(g2,
                    RectangleConstraint.NONE);
            w[1] = size.width;
            h[1] = size.height;
        }
        if (this.leftBlock != null) {
            Size2D size = this.leftBlock.arrange(g2, RectangleConstraint.NONE);
            w[2] = size.width;
            h[2] = size.height;
       }
        if (this.rightBlock != null) {
            Size2D size = this.rightBlock.arrange(g2, RectangleConstraint.NONE);
            w[3] = size.width;
            h[3] = size.height;
        }

        h[2] = Math.max(h[2], h[3]);
        h[3] = h[2];

        if (this.centerBlock != null) {
            Size2D size = this.centerBlock.arrange(g2,
                    RectangleConstraint.NONE);
            w[4] = size.width;
            h[4] = size.height;
        }
        double width = Math.max(w[0], Math.max(w[1], w[2] + w[4] + w[3]));
        double centerHeight = Math.max(h[2], Math.max(h[3], h[4]));
        double height = h[0] + h[1] + centerHeight;
        if (this.topBlock != null) {
            this.topBlock.setBounds(new Rectangle2D.Double(0.0, 0.0, width,
                    h[0]));
        }
        if (this.bottomBlock != null) {
            this.bottomBlock.setBounds(new Rectangle2D.Double(0.0,
                    height - h[1], width, h[1]));
        }
        if (this.leftBlock != null) {
            this.leftBlock.setBounds(new Rectangle2D.Double(0.0, h[0], w[2],
                    centerHeight));
        }
        if (this.rightBlock != null) {
            this.rightBlock.setBounds(new Rectangle2D.Double(width - w[3],
                    h[0], w[3], centerHeight));
        }

        if (this.centerBlock != null) {
            this.centerBlock.setBounds(new Rectangle2D.Double(w[2], h[0],
                    width - w[2] - w[3], centerHeight));
        }
        return new Size2D(width, height);
    }
```

### Metode B — `FlowArrangement.arrangeNN`
- **Lokasi**: `src/main/java/org/jfree/chart/block/FlowArrangement.java:348-385` (`35` baris efektif)
- **Signature**: `protected Size2D arrangeNN(BlockContainer container, Graphics2D g2)`

```java
    protected Size2D arrangeNN(BlockContainer container, Graphics2D g2) {
        double x = 0.0;
        double width = 0.0;
        double maxHeight = 0.0;
        List<Block> blocks = container.getBlocks();
        int blockCount = blocks.size();
        if (blockCount > 0) {
            Size2D[] sizes = new Size2D[blocks.size()];
            for (int i = 0; i < blocks.size(); i++) {
                Block block = blocks.get(i);
                sizes[i] = block.arrange(g2, RectangleConstraint.NONE);
                width = width + sizes[i].getWidth();
                maxHeight = Math.max(sizes[i].height, maxHeight);
                block.setBounds(
                    new Rectangle2D.Double(
                        x, 0.0, sizes[i].width, sizes[i].height
                    )
                );
                x = x + sizes[i].width + this.horizontalGap;
            }
            if (blockCount > 1) {
                width = width + this.horizontalGap * (blockCount - 1);
            }
            if (this.verticalAlignment != VerticalAlignment.TOP) {
                for (int i = 0; i < blocks.size(); i++) {
                    //Block b = (Block) blocks.get(i);
                    if (this.verticalAlignment == VerticalAlignment.CENTER) {
                        //TODO: shift block down by half
                    }
                    else if (this.verticalAlignment
                            == VerticalAlignment.BOTTOM) {
                        //TODO: shift block down to bottom
                    }
                }
            }
        }
        return new Size2D(width, maxHeight);
    }
```

---

## Rank #32 — Stage-1 Pair #379 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.988936** (`prob_ab=0.988690`, `prob_ba=0.989182`) |
| `prob_diff` | `0.000491` |
| `semantic_sim` (Stage-1) | `0.6082` |
| `token_jaccard` (Type-2) | `0.3790` |
| `token_seq_ratio` (Type-2) | `0.2696` |
| `scope` | `same_package` |
| `return_type` | `Size2D` |

### Metode A — `BorderArrangement.arrangeFF`
- **Lokasi**: `src/main/java/org/jfree/chart/block/BorderArrangement.java:412-479` (`67` baris efektif)
- **Signature**: `protected Size2D arrangeFF(BlockContainer container, Graphics2D g2, RectangleConstraint constraint)`

```java
    protected Size2D arrangeFF(BlockContainer container, Graphics2D g2,
                               RectangleConstraint constraint) {
        double[] w = new double[5];
        double[] h = new double[5];
        w[0] = constraint.getWidth();
        if (this.topBlock != null) {
            RectangleConstraint c1 = new RectangleConstraint(w[0], null,
                    LengthConstraintType.FIXED, 0.0,
                    new Range(0.0, constraint.getHeight()),
                    LengthConstraintType.RANGE);
            Size2D size = this.topBlock.arrange(g2, c1);
            h[0] = size.height;
        }
        w[1] = w[0];
        if (this.bottomBlock != null) {
            RectangleConstraint c2 = new RectangleConstraint(w[0], null,
                    LengthConstraintType.FIXED, 0.0, new Range(0.0,
                    constraint.getHeight() - h[0]), LengthConstraintType.RANGE);
            Size2D size = this.bottomBlock.arrange(g2, c2);
            h[1] = size.height;
        }
        h[2] = constraint.getHeight() - h[1] - h[0];
        if (this.leftBlock != null) {
            RectangleConstraint c3 = new RectangleConstraint(0.0,
                    new Range(0.0, constraint.getWidth()),
                    LengthConstraintType.RANGE, h[2], null,
                    LengthConstraintType.FIXED);
            Size2D size = this.leftBlock.arrange(g2, c3);
            w[2] = size.width;
        }
        h[3] = h[2];
        if (this.rightBlock != null) {
            RectangleConstraint c4 = new RectangleConstraint(0.0,
                    new Range(0.0, Math.max(constraint.getWidth() - w[2], 0.0)),
                    LengthConstraintType.RANGE, h[2], null,
                    LengthConstraintType.FIXED);
            Size2D size = this.rightBlock.arrange(g2, c4);
            w[3] = size.width;
        }
        h[4] = h[2];
        w[4] = constraint.getWidth() - w[3] - w[2];
        RectangleConstraint c5 = new RectangleConstraint(w[4], h[4]);
        if (this.centerBlock != null) {
            this.centerBlock.arrange(g2, c5);
        }

        if (this.topBlock != null) {
            this.topBlock.setBounds(new Rectangle2D.Double(0.0, 0.0, w[0],
                    h[0]));
        }
        if (this.bottomBlock != null) {
            this.bottomBlock.setBounds(new Rectangle2D.Double(0.0, h[0] + h[2],
                    w[1], h[1]));
        }
        if (this.leftBlock != null) {
            this.leftBlock.setBounds(new Rectangle2D.Double(0.0, h[0], w[2],
                    h[2]));
        }
        if (this.rightBlock != null) {
            this.rightBlock.setBounds(new Rectangle2D.Double(w[2] + w[4], h[0],
                    w[3], h[3]));
        }
        if (this.centerBlock != null) {
            this.centerBlock.setBounds(new Rectangle2D.Double(w[2], h[0], w[4],
                    h[4]));
        }
        return new Size2D(constraint.getWidth(), constraint.getHeight());
    }
```

### Metode B — `RectangleConstraint.calculateConstrainedSize`
- **Lokasi**: `src/main/java/org/jfree/chart/block/RectangleConstraint.java:309-348` (`40` baris efektif)
- **Signature**: `public Size2D calculateConstrainedSize(Size2D base)`

```java
    public Size2D calculateConstrainedSize(Size2D base) {
        Size2D result = new Size2D();
        if (this.widthConstraintType == LengthConstraintType.NONE) {
            result.width = base.width;
            if (this.heightConstraintType == LengthConstraintType.NONE) {
               result.height = base.height;
            }
            else if (this.heightConstraintType == LengthConstraintType.RANGE) {
               result.height = this.heightRange.constrain(base.height);
            }
            else if (this.heightConstraintType == LengthConstraintType.FIXED) {
               result.height = this.height;
            }
        }
        else if (this.widthConstraintType == LengthConstraintType.RANGE) {
            result.width = this.widthRange.constrain(base.width);
            if (this.heightConstraintType == LengthConstraintType.NONE) {
                result.height = base.height;
            }
            else if (this.heightConstraintType == LengthConstraintType.RANGE) {
                result.height = this.heightRange.constrain(base.height);
            }
            else if (this.heightConstraintType == LengthConstraintType.FIXED) {
                result.height = this.height;
            }
        }
        else if (this.widthConstraintType == LengthConstraintType.FIXED) {
            result.width = this.width;
            if (this.heightConstraintType == LengthConstraintType.NONE) {
                result.height = base.height;
            }
            else if (this.heightConstraintType == LengthConstraintType.RANGE) {
                result.height = this.heightRange.constrain(base.height);
            }
            else if (this.heightConstraintType == LengthConstraintType.FIXED) {
                result.height = this.height;
            }
        }
        return result;
    }
```

---

## Rank #33 — Stage-1 Pair #391 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.988675** (`prob_ab=0.989265`, `prob_ba=0.988085`) |
| `prob_diff` | `0.001180` |
| `semantic_sim` (Stage-1) | `0.6058` |
| `token_jaccard` (Type-2) | `0.4402` |
| `token_seq_ratio` (Type-2) | `0.3081` |
| `scope` | `same_package` |
| `return_type` | `Size2D` |

### Metode A — `BorderArrangement.arrangeNN`
- **Lokasi**: `src/main/java/org/jfree/chart/block/BorderArrangement.java:175-234` (`57` baris efektif)
- **Signature**: `protected Size2D arrangeNN(BlockContainer container, Graphics2D g2)`

```java
    protected Size2D arrangeNN(BlockContainer container, Graphics2D g2) {
        double[] w = new double[5];
        double[] h = new double[5];
        if (this.topBlock != null) {
            Size2D size = this.topBlock.arrange(g2, RectangleConstraint.NONE);
            w[0] = size.width;
            h[0] = size.height;
        }
        if (this.bottomBlock != null) {
            Size2D size = this.bottomBlock.arrange(g2,
                    RectangleConstraint.NONE);
            w[1] = size.width;
            h[1] = size.height;
        }
        if (this.leftBlock != null) {
            Size2D size = this.leftBlock.arrange(g2, RectangleConstraint.NONE);
            w[2] = size.width;
            h[2] = size.height;
       }
        if (this.rightBlock != null) {
            Size2D size = this.rightBlock.arrange(g2, RectangleConstraint.NONE);
            w[3] = size.width;
            h[3] = size.height;
        }

        h[2] = Math.max(h[2], h[3]);
        h[3] = h[2];

        if (this.centerBlock != null) {
            Size2D size = this.centerBlock.arrange(g2,
                    RectangleConstraint.NONE);
            w[4] = size.width;
            h[4] = size.height;
        }
        double width = Math.max(w[0], Math.max(w[1], w[2] + w[4] + w[3]));
        double centerHeight = Math.max(h[2], Math.max(h[3], h[4]));
        double height = h[0] + h[1] + centerHeight;
        if (this.topBlock != null) {
            this.topBlock.setBounds(new Rectangle2D.Double(0.0, 0.0, width,
                    h[0]));
        }
        if (this.bottomBlock != null) {
            this.bottomBlock.setBounds(new Rectangle2D.Double(0.0,
                    height - h[1], width, h[1]));
        }
        if (this.leftBlock != null) {
            this.leftBlock.setBounds(new Rectangle2D.Double(0.0, h[0], w[2],
                    centerHeight));
        }
        if (this.rightBlock != null) {
            this.rightBlock.setBounds(new Rectangle2D.Double(width - w[3],
                    h[0], w[3], centerHeight));
        }

        if (this.centerBlock != null) {
            this.centerBlock.setBounds(new Rectangle2D.Double(w[2], h[0],
                    width - w[2] - w[3], centerHeight));
        }
        return new Size2D(width, height);
    }
```

### Metode B — `ColumnArrangement.arrangeNN`
- **Lokasi**: `src/main/java/org/jfree/chart/block/ColumnArrangement.java:304-342` (`36` baris efektif)
- **Signature**: `protected Size2D arrangeNN(BlockContainer container, Graphics2D g2)`

```java
    protected Size2D arrangeNN(BlockContainer container, Graphics2D g2) {
        double y = 0.0;
        double height = 0.0;
        double maxWidth = 0.0;
        List<Block> blocks = container.getBlocks();
        int blockCount = blocks.size();
        if (blockCount > 0) {
            Size2D[] sizes = new Size2D[blocks.size()];
            for (int i = 0; i < blocks.size(); i++) {
                Block block = blocks.get(i);
                sizes[i] = block.arrange(g2, RectangleConstraint.NONE);
                height = height + sizes[i].getHeight();
                maxWidth = Math.max(sizes[i].width, maxWidth);
                block.setBounds(
                    new Rectangle2D.Double(
                        0.0, y, sizes[i].width, sizes[i].height
                    )
                );
                y = y + sizes[i].height + this.verticalGap;
            }
            if (blockCount > 1) {
                height = height + this.verticalGap * (blockCount - 1);
            }
            if (this.horizontalAlignment != HorizontalAlignment.LEFT) {
                for (int i = 0; i < blocks.size(); i++) {
                    //Block b = (Block) blocks.get(i);
                    if (this.horizontalAlignment
                            == HorizontalAlignment.CENTER) {
                        //TODO: shift block right by half
                    }
                    else if (this.horizontalAlignment
                            == HorizontalAlignment.RIGHT) {
                        //TODO: shift block over to right
                    }
                }
            }
        }
        return new Size2D(maxWidth, height);
    }
```

---

## Rank #34 — Stage-1 Pair #123 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.986592** (`prob_ab=0.977023`, `prob_ba=0.996161`) |
| `prob_diff` | `0.019138` |
| `semantic_sim` (Stage-1) | `0.7041` |
| `token_jaccard` (Type-2) | `0.4005` |
| `token_seq_ratio` (Type-2) | `0.4673` |
| `scope` | `cross_package` |
| `return_type` | `Range` |

### Metode A — `DatasetUtils.iterateZBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:1306-1355` (`46` baris efektif)
- **Signature**: `public static <S extends Comparable<S>> Range iterateZBounds( XYZDataset<S> dataset, boolean includeInterval)`

```java
    public static <S extends Comparable<S>> Range iterateZBounds(
            XYZDataset<S> dataset, boolean includeInterval) {
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int seriesCount = dataset.getSeriesCount();

        if (includeInterval && dataset instanceof IntervalXYZDataset) {
            @SuppressWarnings("unchecked")
            IntervalXYZDataset<S> intervalDataset = (IntervalXYZDataset) dataset;
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    // first apply the z-value itself
                    double value = dataset.getZValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                    
                    Number start = intervalDataset.getStartZValue(series, item);
                    if (start != null && !Double.isNaN(start.doubleValue())) {
                        minimum = Math.min(minimum, start.doubleValue());
                        maximum = Math.max(maximum, start.doubleValue());                        
                    }
                    Number end = intervalDataset.getEndZValue(series, item);
                    if (end != null && !Double.isNaN(end.doubleValue())) {
                        minimum = Math.min(minimum, end.doubleValue());
                        maximum = Math.max(maximum, end.doubleValue());                        
                    }
                }
            }            
        } else {
            for (int series = 0; series < seriesCount; series++) {
                int itemCount = dataset.getItemCount(series);
                for (int item = 0; item < itemCount; item++) {
                    double value = dataset.getZValue(series, item);
                    if (!Double.isNaN(value)) {
                        minimum = Math.min(minimum, value);
                        maximum = Math.max(maximum, value);
                    }
                }
            }
        }

        if (minimum == Double.POSITIVE_INFINITY) {
            return null;
        } else {
            return new Range(minimum, maximum);
        }
    }
```

### Metode B — `XYSeriesCollection.getDomainBounds`
- **Lokasi**: `src/main/java/org/jfree/data/xy/XYSeriesCollection.java:519-546` (`28` baris efektif)
- **Signature**: `@Override public Range getDomainBounds(boolean includeInterval)`

```java
    @Override
    public Range getDomainBounds(boolean includeInterval) {
        if (includeInterval) {
            return this.intervalDelegate.getDomainBounds(true);
        }
        else {
            double lower = Double.POSITIVE_INFINITY;
            double upper = Double.NEGATIVE_INFINITY;
            int seriesCount = getSeriesCount();
            for (int s = 0; s < seriesCount; s++) {
                XYSeries<S> series = getSeries(s);
                double minX = series.getMinX();
                if (!Double.isNaN(minX)) {
                    lower = Math.min(lower, minX);
                }
                double maxX = series.getMaxX();
                if (!Double.isNaN(maxX)) {
                    upper = Math.max(upper, maxX);
                }
            }
            if (lower > upper) {
                return null;
            }
            else {
                return new Range(lower, upper);
            }
        }
    }
```

---

## Rank #35 — Stage-1 Pair #373 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.986427** (`prob_ab=0.981736`, `prob_ba=0.991118`) |
| `prob_diff` | `0.009382` |
| `semantic_sim` (Stage-1) | `0.6107` |
| `token_jaccard` (Type-2) | `0.4067` |
| `token_seq_ratio` (Type-2) | `0.2020` |
| `scope` | `same_package` |
| `return_type` | `Size2D` |

### Metode A — `BorderArrangement.arrangeRR`
- **Lokasi**: `src/main/java/org/jfree/chart/block/BorderArrangement.java:330-401` (`70` baris efektif)
- **Signature**: `protected Size2D arrangeRR(BlockContainer container, Range widthRange, Range heightRange, Graphics2D g2)`

```java
    protected Size2D arrangeRR(BlockContainer container,
                               Range widthRange, Range heightRange,
                               Graphics2D g2) {
        double[] w = new double[5];
        double[] h = new double[5];
        if (this.topBlock != null) {
            RectangleConstraint c1 = new RectangleConstraint(widthRange,
                    heightRange);
            Size2D size = this.topBlock.arrange(g2, c1);
            w[0] = size.width;
            h[0] = size.height;
        }
        if (this.bottomBlock != null) {
            Range heightRange2 = Range.shift(heightRange, -h[0], false);
            RectangleConstraint c2 = new RectangleConstraint(widthRange,
                    heightRange2);
            Size2D size = this.bottomBlock.arrange(g2, c2);
            w[1] = size.width;
            h[1] = size.height;
        }
        Range heightRange3 = Range.shift(heightRange, -(h[0] + h[1]));
        if (this.leftBlock != null) {
            RectangleConstraint c3 = new RectangleConstraint(widthRange,
                    heightRange3);
            Size2D size = this.leftBlock.arrange(g2, c3);
            w[2] = size.width;
            h[2] = size.height;
        }
        Range widthRange2 = Range.shift(widthRange, -w[2], false);
        if (this.rightBlock != null) {
            RectangleConstraint c4 = new RectangleConstraint(widthRange2,
                    heightRange3);
            Size2D size = this.rightBlock.arrange(g2, c4);
            w[3] = size.width;
            h[3] = size.height;
        }

        h[2] = Math.max(h[2], h[3]);
        h[3] = h[2];
        Range widthRange3 = Range.shift(widthRange, -(w[2] + w[3]), false);
        if (this.centerBlock != null) {
            RectangleConstraint c5 = new RectangleConstraint(widthRange3,
                    heightRange3);
            Size2D size = this.centerBlock.arrange(g2, c5);
            w[4] = size.width;
            h[4] = size.height;
        }
        double width = Math.max(w[0], Math.max(w[1], w[2] + w[4] + w[3]));
        double height = h[0] + h[1] + Math.max(h[2], Math.max(h[3], h[4]));
        if (this.topBlock != null) {
            this.topBlock.setBounds(new Rectangle2D.Double(0.0, 0.0, width,
                    h[0]));
        }
        if (this.bottomBlock != null) {
            this.bottomBlock.setBounds(new Rectangle2D.Double(0.0,
                    height - h[1], width, h[1]));
        }
        if (this.leftBlock != null) {
            this.leftBlock.setBounds(new Rectangle2D.Double(0.0, h[0], w[2],
                    h[2]));
        }
        if (this.rightBlock != null) {
            this.rightBlock.setBounds(new Rectangle2D.Double(width - w[3],
                    h[0], w[3], h[3]));
        }

        if (this.centerBlock != null) {
            this.centerBlock.setBounds(new Rectangle2D.Double(w[2], h[0],
                    width - w[2] - w[3], height - h[0] - h[1]));
        }
        return new Size2D(width, height);
    }
```

### Metode B — `ColumnArrangement.arrangeNF`
- **Lokasi**: `src/main/java/org/jfree/chart/block/ColumnArrangement.java:189-241` (`48` baris efektif)
- **Signature**: `protected Size2D arrangeNF(BlockContainer container, Graphics2D g2, RectangleConstraint constraint)`

```java
    protected Size2D arrangeNF(BlockContainer container, Graphics2D g2,
                               RectangleConstraint constraint) {

        List<Block> blocks = container.getBlocks();

        double height = constraint.getHeight();
        if (height <= 0.0) {
            height = Double.POSITIVE_INFINITY;
        }

        double x = 0.0;
        double y = 0.0;
        double maxWidth = 0.0;
        List<Block> itemsInColumn = new ArrayList<>();
        for (Block block : blocks) {
            Size2D size = block.arrange(g2, RectangleConstraint.NONE);
            if (y + size.height <= height) {
                itemsInColumn.add(block);
                block.setBounds(
                    new Rectangle2D.Double(x, y, size.width, size.height)
                );
                y = y + size.height + this.verticalGap;
                maxWidth = Math.max(maxWidth, size.width);
            }
            else {
                if (itemsInColumn.isEmpty()) {
                    // place in this column (truncated) anyway
                    block.setBounds(
                        new Rectangle2D.Double(
                            x, y, size.width, Math.min(size.height, height - y)
                        )
                    );
                    y = 0.0;
                    x = x + size.width + this.horizontalGap;
                }
                else {
                    // start new column
                    itemsInColumn.clear();
                    x = x + maxWidth + this.horizontalGap;
                    y = 0.0;
                    maxWidth = size.width;
                    block.setBounds(
                        new Rectangle2D.Double(
                            x, y, size.width, Math.min(size.height, height)
                        )
                    );
                    y = size.height + this.verticalGap;
                    itemsInColumn.add(block);
                }
            }
        }
        return new Size2D(x + maxWidth, constraint.getHeight());
    }
```

---

## Rank #36 — Stage-1 Pair #314 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.986093** (`prob_ab=0.984811`, `prob_ba=0.987375`) |
| `prob_diff` | `0.002564` |
| `semantic_sim` (Stage-1) | `0.6302` |
| `token_jaccard` (Type-2) | `0.4840` |
| `token_seq_ratio` (Type-2) | `0.3935` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `CategoryPlot.drawDomainGridlines`
- **Lokasi**: `src/main/java/org/jfree/chart/plot/CategoryPlot.java:3691-3714` (`23` baris efektif)
- **Signature**: `protected void drawDomainGridlines(Graphics2D g2, Rectangle2D dataArea)`

```java
    protected void drawDomainGridlines(Graphics2D g2, Rectangle2D dataArea) {

        if (!isDomainGridlinesVisible()) {
            return;
        }
        CategoryAnchor anchor = getDomainGridlinePosition();
        RectangleEdge domainAxisEdge = getDomainAxisEdge();
        CategoryDataset<R, C> dataset = getDataset();
        if (dataset == null) {
            return;
        }
        CategoryAxis axis = getDomainAxis();
        if (axis != null) {
            int columnCount = dataset.getColumnCount();
            for (int c = 0; c < columnCount; c++) {
                double xx = axis.getCategoryJava2DCoordinate(anchor, c,
                        columnCount, dataArea, domainAxisEdge);
                CategoryItemRenderer renderer1 = getRenderer();
                if (renderer1 != null) {
                    renderer1.drawDomainGridline(g2, this, dataArea, xx);
                }
            }
        }
    }
```

### Metode B — `LevelRenderer.calculateItemWidth`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/category/LevelRenderer.java:183-218` (`35` baris efektif)
- **Signature**: `protected void calculateItemWidth(CategoryPlot plot, Rectangle2D dataArea, int rendererIndex, CategoryItemRendererState state)`

```java
    protected void calculateItemWidth(CategoryPlot plot,
            Rectangle2D dataArea, int rendererIndex,
            CategoryItemRendererState state) {

        CategoryAxis domainAxis = getDomainAxis(plot, rendererIndex);
        CategoryDataset dataset = plot.getDataset(rendererIndex);
        if (dataset != null) {
            int columns = dataset.getColumnCount();
            int rows = state.getVisibleSeriesCount() >= 0
                    ? state.getVisibleSeriesCount() : dataset.getRowCount();
            double space = 0.0;
            PlotOrientation orientation = plot.getOrientation();
            if (orientation == PlotOrientation.HORIZONTAL) {
                space = dataArea.getHeight();
            } else if (orientation == PlotOrientation.VERTICAL) {
                space = dataArea.getWidth();
            }
            double maxWidth = space * getMaximumItemWidth();
            double categoryMargin = 0.0;
            double currentItemMargin = 0.0;
            if (columns > 1) {
                categoryMargin = domainAxis.getCategoryMargin();
            }
            if (rows > 1) {
                currentItemMargin = getItemMargin();
            }
            double used = space * (1 - domainAxis.getLowerMargin()
                                     - domainAxis.getUpperMargin()
                                     - categoryMargin - currentItemMargin);
            if ((rows * columns) > 0) {
                state.setBarWidth(Math.min(used / (rows * columns), maxWidth));
            } else {
                state.setBarWidth(Math.min(used, maxWidth));
            }
        }
    }
```

---

## Rank #37 — Stage-1 Pair #338 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.986093** (`prob_ab=0.984811`, `prob_ba=0.987375`) |
| `prob_diff` | `0.002564` |
| `semantic_sim` (Stage-1) | `0.6249` |
| `token_jaccard` (Type-2) | `0.4840` |
| `token_seq_ratio` (Type-2) | `0.3935` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `CategoryPlot.drawDomainGridlines`
- **Lokasi**: `src/main/java/org/jfree/chart/plot/CategoryPlot.java:3691-3714` (`23` baris efektif)
- **Signature**: `protected void drawDomainGridlines(Graphics2D g2, Rectangle2D dataArea)`

```java
    protected void drawDomainGridlines(Graphics2D g2, Rectangle2D dataArea) {

        if (!isDomainGridlinesVisible()) {
            return;
        }
        CategoryAnchor anchor = getDomainGridlinePosition();
        RectangleEdge domainAxisEdge = getDomainAxisEdge();
        CategoryDataset<R, C> dataset = getDataset();
        if (dataset == null) {
            return;
        }
        CategoryAxis axis = getDomainAxis();
        if (axis != null) {
            int columnCount = dataset.getColumnCount();
            for (int c = 0; c < columnCount; c++) {
                double xx = axis.getCategoryJava2DCoordinate(anchor, c,
                        columnCount, dataArea, domainAxisEdge);
                CategoryItemRenderer renderer1 = getRenderer();
                if (renderer1 != null) {
                    renderer1.drawDomainGridline(g2, this, dataArea, xx);
                }
            }
        }
    }
```

### Metode B — `BarRenderer.calculateBarWidth`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/category/BarRenderer.java:669-707` (`38` baris efektif)
- **Signature**: `protected void calculateBarWidth(CategoryPlot plot, Rectangle2D dataArea, int rendererIndex, CategoryItemRendererState state)`

```java
    protected void calculateBarWidth(CategoryPlot plot,
                                     Rectangle2D dataArea,
                                     int rendererIndex,
                                     CategoryItemRendererState state) {

        CategoryAxis domainAxis = getDomainAxis(plot, rendererIndex);
        CategoryDataset dataset = plot.getDataset(rendererIndex);
        if (dataset != null) {
            int columns = dataset.getColumnCount();
            int rows = state.getVisibleSeriesCount() >= 0
                    ? state.getVisibleSeriesCount() : dataset.getRowCount();
            double space = 0.0;
            PlotOrientation orientation = plot.getOrientation();
            if (orientation == PlotOrientation.HORIZONTAL) {
                space = dataArea.getHeight();
            }
            else if (orientation == PlotOrientation.VERTICAL) {
                space = dataArea.getWidth();
            }
            double maxWidth = space * getMaximumBarWidth();
            double categoryMargin = 0.0;
            double currentItemMargin = 0.0;
            if (columns > 1) {
                categoryMargin = domainAxis.getCategoryMargin();
            }
            if (rows > 1) {
                currentItemMargin = getItemMargin();
            }
            double used = space * (1 - domainAxis.getLowerMargin()
                                     - domainAxis.getUpperMargin()
                                     - categoryMargin - currentItemMargin);
            if ((rows * columns) > 0) {
                state.setBarWidth(Math.min(used / (rows * columns), maxWidth));
            }
            else {
                state.setBarWidth(Math.min(used, maxWidth));
            }
        }
    }
```

---

## Rank #38 — Stage-1 Pair #2 (`same_class`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.985021** (`prob_ab=0.981945`, `prob_ba=0.988096`) |
| `prob_diff` | `0.006152` |
| `semantic_sim` (Stage-1) | `0.9249` |
| `token_jaccard` (Type-2) | `0.4188` |
| `token_seq_ratio` (Type-2) | `0.4846` |
| `scope` | `same_class` |
| `return_type` | `Point2D[]` |

### Metode A — `XYBezierRenderer.getInitalPoints`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/XYBezierRenderer.java:510-517` (`8` baris efektif)
- **Signature**: `private Point2D[] getInitalPoints(XYBezierState s)`

```java
	private Point2D[] getInitalPoints(XYBezierState s) {
		Point2D[] initial3Points = new Point2D[3];
		initial3Points[0] = s.points.get(0);
		initial3Points[1] = s.points.get(1);
		initial3Points[2] = s.points.get(2);
		Point2D[] pInitial = calcSegmentPointsInitial(initial3Points);// TENSION = 1.5
		return pInitial;
	}
```

### Metode B — `XYBezierRenderer.calcSegmentPointsFinal`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/XYBezierRenderer.java:551-570` (`14` baris efektif)
- **Signature**: `private Point2D[] calcSegmentPointsFinal(Point2D[] original3P)`

```java
	private Point2D[] calcSegmentPointsFinal(Point2D[] original3P) {
		/*
		 * Each segment is defined by its two endpoints and two control points. A
		 * control point determines the tangent at the corresponding endpoint.
		 */
		Point2D[] points = new Point2D[4];
		points[0] = original3P[2];// Endpoint 1
		points[3] = original3P[3];// Endpoint 2
		// Control point 2: points[2]
		Point2D auxInitial = calcUnitaryVector(original3P[3], original3P[2]);
		points[2] = original3P[3];// new Point2D.Double(x0, y0);
		// Control point 1
		Point2D aux1 = calcUnitaryVector(original3P[3], original3P[2]);
		Point2D aux2 = calcUnitaryVector(original3P[1], original3P[2]);
		Point2D aux3 = calcUnitaryVector(aux1, aux2);
		double x = original3P[2].getX() + tension * aux3.getX();
		double y = original3P[2].getY() + tension * aux3.getY();
		points[1] = new Point2D.Double(x, y);
		return points;
	}
```

---

## Rank #39 — Stage-1 Pair #173 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.983266** (`prob_ab=0.970409`, `prob_ba=0.996123`) |
| `prob_diff` | `0.025714` |
| `semantic_sim` (Stage-1) | `0.6793` |
| `token_jaccard` (Type-2) | `0.4075` |
| `token_seq_ratio` (Type-2) | `0.2628` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `JSONValue.writeJSONString`
- **Lokasi**: `src/main/java/org/jfree/data/json/impl/JSONValue.java:146-211` (`56` baris efektif)
- **Signature**: `public static void writeJSONString(Object value, Writer out) throws IOException`

```java
    public static void writeJSONString(Object value, Writer out) 
            throws IOException {
        if (value == null) {
            out.write("null");
            return;
        }
        
        if (value instanceof String) {        
            out.write('\"');
            out.write(escape((String) value));
            out.write('\"');
            return;
        }
        
        if (value instanceof Double) {
            if(((Double) value).isInfinite() || ((Double) value).isNaN()) {
                out.write("null");
            }
            else {
                out.write(value.toString());
            }
            return;
        }
        
        if (value instanceof Float) {
            if (((Float) value).isInfinite() || ((Float) value).isNaN()) {
                out.write("null");
            }
            else {
                out.write(value.toString());
            }
            return;
        }        
        
        if (value instanceof Number) {
            out.write(value.toString());
            return;
        }
        
        if (value instanceof Boolean) {
            out.write(value.toString());
            return;
        }
        
        if ((value instanceof JSONStreamAware)) {
            ((JSONStreamAware) value).writeJSONString(out);
            return;
        }
        
        if ((value instanceof JSONAware)) {
            out.write(((JSONAware) value).toJSONString());
            return;
        }
        
        if (value instanceof Map) {
            JSONObject.writeJSONString((Map) value, out);
            return;
        }
        
        if (value instanceof List) {
            JSONArray.writeJSONString((List) value, out);
            return;
        }
        
        out.write(value.toString());
    }
```

### Metode B — `XYSeries.updateBoundsForRemovedItem`
- **Lokasi**: `src/main/java/org/jfree/data/xy/XYSeries.java:231-260` (`30` baris efektif)
- **Signature**: `private void updateBoundsForRemovedItem(XYDataItem item)`

```java
    private void updateBoundsForRemovedItem(XYDataItem item) {
        boolean itemContributesToXBounds = false;
        boolean itemContributesToYBounds = false;
        double x = item.getXValue();
        if (!Double.isNaN(x)) {
            if (x <= this.minX || x >= this.maxX) {
                itemContributesToXBounds = true;
            }
        }
        if (item.getY() != null) {
            double y = item.getYValue();
            if (!Double.isNaN(y)) {
                if (y <= this.minY || y >= this.maxY) {
                    itemContributesToYBounds = true;
                }
            }
        }
        if (itemContributesToYBounds) {
            findBoundsByIteration();
        }
        else if (itemContributesToXBounds) {
            if (getAutoSort()) {
                this.minX = getX(0).doubleValue();
                this.maxX = getX(getItemCount() - 1).doubleValue();
            }
            else {
                findBoundsByIteration();
            }
        }
    }
```

---

## Rank #40 — Stage-1 Pair #102 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.982787** (`prob_ab=0.989928`, `prob_ba=0.975647`) |
| `prob_diff` | `0.014282` |
| `semantic_sim` (Stage-1) | `0.7206` |
| `token_jaccard` (Type-2) | `0.4896` |
| `token_seq_ratio` (Type-2) | `0.3706` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `CSV.extractRowKeyAndData`
- **Lokasi**: `src/main/java/org/jfree/data/io/CSV.java:149-180` (`32` baris efektif)
- **Signature**: `private void extractRowKeyAndData(String line, DefaultCategoryDataset dataset, List columnKeys)`

```java
    private void extractRowKeyAndData(String line,
                                      DefaultCategoryDataset dataset,
                                      List columnKeys) {
        Comparable rowKey = null;
        int fieldIndex = 0;
        int start = 0;
        for (int i = 0; i < line.length(); i++) {
            if (line.charAt(i) == this.fieldDelimiter) {
                if (fieldIndex == 0) {  // first field contains the row key
                    String key = line.substring(start, i);
                    rowKey = removeStringDelimiters(key);
                }
                else {  // remaining fields contain values
                    Double value = Double.valueOf(
                        removeStringDelimiters(line.substring(start, i))
                    );
                    dataset.addValue(
                        value, rowKey,
                        (Comparable) columnKeys.get(fieldIndex - 1)
                    );
                }
                start = i + 1;
                fieldIndex++;
            }
        }
        Double value = Double.valueOf(
            removeStringDelimiters(line.substring(start, line.length()))
        );
        dataset.addValue(
            value, rowKey, (Comparable) columnKeys.get(fieldIndex - 1)
        );
    }
```

### Metode B — `TimeSeriesTableModel.setValueAt`
- **Lokasi**: `src/main/java/org/jfree/data/time/TimeSeriesTableModel.java:228-254` (`22` baris efektif)
- **Signature**: `@Override public void setValueAt(Object value, int row, int column)`

```java
    @Override
    public void setValueAt(Object value, int row, int column) {

        if (row < this.series.getItemCount()) {

            // update the time series appropriately
            if (column == 1) {
                try {
                    Double v = Double.valueOf(value.toString());
                    this.series.update(row, v);

                }
                catch (NumberFormatException nfe) {
                    System.err.println("Number format exception");
                }
            }
        }
        else {
            if (column == 0) {
                // this.series.getClass().valueOf(value.toString());
                this.newTimePeriod = null;
            }
            else if (column == 1) {
                this.newValue = Double.valueOf(value.toString());
            }
        }
    }
```

---

## Rank #41 — Stage-1 Pair #96 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.981564** (`prob_ab=0.972650`, `prob_ba=0.990478`) |
| `prob_diff` | `0.017828` |
| `semantic_sim` (Stage-1) | `0.7274` |
| `token_jaccard` (Type-2) | `0.4306` |
| `token_seq_ratio` (Type-2) | `0.3940` |
| `scope` | `same_package` |
| `return_type` | `void` |

### Metode A — `DeviationRenderer.drawItem`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/DeviationRenderer.java:256-354` (`78` baris efektif)
- **Signature**: `@Override public void drawItem(Graphics2D g2, XYItemRendererState state, Rectangle2D dataArea, PlotRenderingInfo info, XYPlot plot, ValueAxis domainAxis, ValueAxis rangeAxis, XYDataset dataset, int series, int item, CrosshairState crosshairState, int pass)`

```java
    @Override
    public void drawItem(Graphics2D g2, XYItemRendererState state,
            Rectangle2D dataArea, PlotRenderingInfo info, XYPlot plot,
            ValueAxis domainAxis, ValueAxis rangeAxis, XYDataset dataset,
            int series, int item, CrosshairState crosshairState, int pass) {

        // do nothing if item is not visible
        if (!getItemVisible(series, item)) {
            return;
        }

        // first pass draws the shading
        if (pass == 0) {
            IntervalXYDataset intervalDataset = (IntervalXYDataset) dataset;
            State drState = (State) state;

            double x = intervalDataset.getXValue(series, item);
            double yLow = intervalDataset.getStartYValue(series, item);
            double yHigh  = intervalDataset.getEndYValue(series, item);

            RectangleEdge xAxisLocation = plot.getDomainAxisEdge();
            RectangleEdge yAxisLocation = plot.getRangeAxisEdge();

            double xx = domainAxis.valueToJava2D(x, dataArea, xAxisLocation);
            double yyLow = rangeAxis.valueToJava2D(yLow, dataArea,
                    yAxisLocation);
            double yyHigh = rangeAxis.valueToJava2D(yHigh, dataArea,
                    yAxisLocation);

            PlotOrientation orientation = plot.getOrientation();
            if (orientation == PlotOrientation.HORIZONTAL) {
                drState.lowerCoordinates.add(new double[] {yyLow, xx});
                drState.upperCoordinates.add(new double[] {yyHigh, xx});
            }
            else if (orientation == PlotOrientation.VERTICAL) {
                drState.lowerCoordinates.add(new double[] {xx, yyLow});
                drState.upperCoordinates.add(new double[] {xx, yyHigh});
            }

            if (item == (dataset.getItemCount(series) - 1)) {
                // last item in series, draw the lot...
                // set up the alpha-transparency...
                Composite originalComposite = g2.getComposite();
                g2.setComposite(AlphaComposite.getInstance(
                        AlphaComposite.SRC_OVER, this.alpha));
                g2.setPaint(getItemFillPaint(series, item));
                GeneralPath area = new GeneralPath(GeneralPath.WIND_NON_ZERO,
                        drState.lowerCoordinates.size() 
                        + drState.upperCoordinates.size());
                double[] coords = (double[]) drState.lowerCoordinates.get(0);
                area.moveTo((float) coords[0], (float) coords[1]);
                for (int i = 1; i < drState.lowerCoordinates.size(); i++) {
                    coords = (double[]) drState.lowerCoordinates.get(i);
                    area.lineTo((float) coords[0], (float) coords[1]);
                }
                int count = drState.upperCoordinates.size();
                coords = (double[]) drState.upperCoordinates.get(count - 1);
                area.lineTo((float) coords[0], (float) coords[1]);
                for (int i = count - 2; i >= 0; i--) {
                    coords = (double[]) drState.upperCoordinates.get(i);
                    area.lineTo((float) coords[0], (float) coords[1]);
                }
                area.closePath();
                g2.fill(area);
                g2.setComposite(originalComposite);

                drState.lowerCoordinates.clear();
                drState.upperCoordinates.clear();
            }
        }
        if (isLinePass(pass)) {

            // the following code handles the line for the y-values...it's
            // all done by code in the super class
            if (item == 0) {
                State s = (State) state;
                s.seriesPath.reset();
                s.setLastPointGood(false);
            }

            if (getItemLineVisible(series, item)) {
                drawPrimaryLineAsPath(state, g2, plot, dataset, pass,
                        series, item, domainAxis, rangeAxis, dataArea);
            }
        }

        // second pass adds shapes where the items are ..
        else if (isItemPass(pass)) {

            // setup for collecting optional entity info...
            EntityCollection entities = null;
            if (info != null) {
                entities = info.getOwner().getEntityCollection();
            }

            drawSecondaryPass(g2, plot, dataset, pass, series, item,
                    domainAxis, dataArea, rangeAxis, crosshairState, entities);
        }
    }
```

### Metode B — `XYLineAndShapeRenderer.drawPrimaryLine`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/XYLineAndShapeRenderer.java:774-828` (`46` baris efektif)
- **Signature**: `protected void drawPrimaryLine(XYItemRendererState state, Graphics2D g2, XYPlot plot, XYDataset dataset, int pass, int series, int item, ValueAxis domainAxis, ValueAxis rangeAxis, Rectangle2D dataArea)`

```java
    protected void drawPrimaryLine(XYItemRendererState state,
                                   Graphics2D g2,
                                   XYPlot plot,
                                   XYDataset dataset,
                                   int pass,
                                   int series,
                                   int item,
                                   ValueAxis domainAxis,
                                   ValueAxis rangeAxis,
                                   Rectangle2D dataArea) {
        if (item == 0) {
            return;
        }

        // get the data point...
        double x1 = dataset.getXValue(series, item);
        double y1 = dataset.getYValue(series, item);
        if (Double.isNaN(y1) || Double.isNaN(x1)) {
            return;
        }

        double x0 = dataset.getXValue(series, item - 1);
        double y0 = dataset.getYValue(series, item - 1);
        if (Double.isNaN(y0) || Double.isNaN(x0)) {
            return;
        }

        RectangleEdge xAxisLocation = plot.getDomainAxisEdge();
        RectangleEdge yAxisLocation = plot.getRangeAxisEdge();

        double transX0 = domainAxis.valueToJava2D(x0, dataArea, xAxisLocation);
        double transY0 = rangeAxis.valueToJava2D(y0, dataArea, yAxisLocation);

        double transX1 = domainAxis.valueToJava2D(x1, dataArea, xAxisLocation);
        double transY1 = rangeAxis.valueToJava2D(y1, dataArea, yAxisLocation);

        // only draw if we have good values
        if (Double.isNaN(transX0) || Double.isNaN(transY0)
            || Double.isNaN(transX1) || Double.isNaN(transY1)) {
            return;
        }

        PlotOrientation orientation = plot.getOrientation();
        boolean visible;
        if (orientation == PlotOrientation.HORIZONTAL) {
            state.workingLine.setLine(transY0, transX0, transY1, transX1);
        }
        else if (orientation == PlotOrientation.VERTICAL) {
            state.workingLine.setLine(transX0, transY0, transX1, transY1);
        }
        visible = LineUtils.clipLine(state.workingLine, dataArea);
        if (visible) {
            drawFirstPassShape(g2, pass, series, item, state.workingLine);
        }
    }
```

---

## Rank #42 — Stage-1 Pair #5 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.979688** (`prob_ab=0.986649`, `prob_ba=0.972727`) |
| `prob_diff` | `0.013922` |
| `semantic_sim` (Stage-1) | `0.8393` |
| `token_jaccard` (Type-2) | `0.4628` |
| `token_seq_ratio` (Type-2) | `0.3319` |
| `scope` | `same_package` |
| `return_type` | `void` |

### Metode A — `DeviationStepRenderer.drawPrimaryLineAsPath`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/DeviationStepRenderer.java:241-287` (`40` baris efektif)
- **Signature**: `protected void drawPrimaryLineAsPath(XYItemRendererState state, Graphics2D g2, XYPlot plot, XYDataset dataset, int pass, int series, int item, ValueAxis domainAxis, ValueAxis rangeAxis, Rectangle2D dataArea)`

```java
    protected void drawPrimaryLineAsPath(XYItemRendererState state,
                                         Graphics2D g2, XYPlot plot, XYDataset dataset, int pass,
                                         int series, int item, ValueAxis domainAxis, ValueAxis rangeAxis,
                                         Rectangle2D dataArea) {

        RectangleEdge xAxisLocation = plot.getDomainAxisEdge();
        RectangleEdge yAxisLocation = plot.getRangeAxisEdge();

        // get the data point...
        double x1 = dataset.getXValue(series, item);
        double y1 = dataset.getYValue(series, item);
        double transX1 = domainAxis.valueToJava2D(x1, dataArea, xAxisLocation);
        double transY1 = rangeAxis.valueToJava2D(y1, dataArea, yAxisLocation);

        XYLineAndShapeRenderer.State s = (XYLineAndShapeRenderer.State) state;
        // update path to reflect latest point
        if (!Double.isNaN(transX1) && !Double.isNaN(transY1)) {
            float x = (float) transX1;
            float y = (float) transY1;
            PlotOrientation orientation = plot.getOrientation();
            if (orientation == PlotOrientation.HORIZONTAL) {
                x = (float) transY1;
                y = (float) transX1;
            }
            if (s.isLastPointGood()) {
                if (item > 0) {
                    if (orientation == PlotOrientation.HORIZONTAL) {
                        s.seriesPath.lineTo(s.seriesPath.getCurrentPoint().getX(), y);
                    } else {
                        s.seriesPath.lineTo(x, s.seriesPath.getCurrentPoint().getY());
                    }
                }
                s.seriesPath.lineTo(x, y);
            }
            else {
                s.seriesPath.moveTo(x, y);
            }
            s.setLastPointGood(true);
        } else {
            s.setLastPointGood(false);
        }
        // if this is the last item, draw the path ...
        if (item == s.getLastItemIndex()) {
            // draw path
            drawFirstPassShape(g2, pass, series, item, s.seriesPath);
        }
    }
```

### Metode B — `VectorRenderer.drawItem`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/VectorRenderer.java:207-288` (`72` baris efektif)
- **Signature**: `@Override public void drawItem(Graphics2D g2, XYItemRendererState state, Rectangle2D dataArea, PlotRenderingInfo info, XYPlot plot, ValueAxis domainAxis, ValueAxis rangeAxis, XYDataset dataset, int series, int item, CrosshairState crosshairState, int pass)`

```java
    @Override
    public void drawItem(Graphics2D g2, XYItemRendererState state,
            Rectangle2D dataArea, PlotRenderingInfo info, XYPlot plot,
            ValueAxis domainAxis, ValueAxis rangeAxis, XYDataset dataset,
            int series, int item, CrosshairState crosshairState, int pass) {

        double x = dataset.getXValue(series, item);
        double y = dataset.getYValue(series, item);
        double dx = 0.0;
        double dy = 0.0;
        if (dataset instanceof VectorXYDataset) {
            dx = ((VectorXYDataset) dataset).getVectorXValue(series, item);
            dy = ((VectorXYDataset) dataset).getVectorYValue(series, item);
        }
        double xx0 = domainAxis.valueToJava2D(x, dataArea,
                plot.getDomainAxisEdge());
        double yy0 = rangeAxis.valueToJava2D(y, dataArea,
                plot.getRangeAxisEdge());
        double xx1 = domainAxis.valueToJava2D(x + dx, dataArea,
                plot.getDomainAxisEdge());
        double yy1 = rangeAxis.valueToJava2D(y + dy, dataArea,
                plot.getRangeAxisEdge());
        Line2D line;
        PlotOrientation orientation = plot.getOrientation();
        if (orientation.equals(PlotOrientation.HORIZONTAL)) {
            line = new Line2D.Double(yy0, xx0, yy1, xx1);
        }
        else {
            line = new Line2D.Double(xx0, yy0, xx1, yy1);
        }
        g2.setPaint(getItemPaint(series, item));
        g2.setStroke(getItemStroke(series, item));
        g2.draw(line);

        // calculate the arrow head and draw it...
        double dxx = (xx1 - xx0);
        double dyy = (yy1 - yy0);
        double bx = xx0 + (1.0 - this.baseLength) * dxx;
        double by = yy0 + (1.0 - this.baseLength) * dyy;

        double cx = xx0 + (1.0 - this.headLength) * dxx;
        double cy = yy0 + (1.0 - this.headLength) * dyy;

        double angle = 0.0;
        if (dxx != 0.0) {
            angle = Math.PI / 2.0 - Math.atan(dyy / dxx);
        }
        double deltaX = 2.0 * Math.cos(angle);
        double deltaY = 2.0 * Math.sin(angle);

        double leftx = cx + deltaX;
        double lefty = cy - deltaY;
        double rightx = cx - deltaX;
        double righty = cy + deltaY;

        GeneralPath p = new GeneralPath();
        if (orientation == PlotOrientation.VERTICAL) {
            p.moveTo((float) xx1, (float) yy1);
            p.lineTo((float) rightx, (float) righty);
            p.lineTo((float) bx, (float) by);
            p.lineTo((float) leftx, (float) lefty);
        }
        else {  // orientation is HORIZONTAL
            p.moveTo((float) yy1, (float) xx1);
            p.lineTo((float) righty, (float) rightx);
            p.lineTo((float) by, (float) bx);
            p.lineTo((float) lefty, (float) leftx);
        }
        p.closePath();
        g2.draw(p);

        // setup for collecting optional entity info...
        EntityCollection entities;
        if (info != null) {
            entities = info.getOwner().getEntityCollection();
            if (entities != null) {
                addEntity(entities, line.getBounds(), dataset, series, item,
                        0.0, 0.0);
            }
        }

    }
```

---

## Rank #43 — Stage-1 Pair #37 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.979061** (`prob_ab=0.969237`, `prob_ba=0.988885`) |
| `prob_diff` | `0.019648` |
| `semantic_sim` (Stage-1) | `0.7713` |
| `token_jaccard` (Type-2) | `0.4375` |
| `token_seq_ratio` (Type-2) | `0.2826` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `DialValueIndicator.draw`
- **Lokasi**: `src/main/java/org/jfree/chart/plot/dial/DialValueIndicator.java:550-612` (`42` baris efektif)
- **Signature**: `@Override public void draw(Graphics2D g2, DialPlot plot, Rectangle2D frame, Rectangle2D view)`

```java
    @Override
    public void draw(Graphics2D g2, DialPlot plot, Rectangle2D frame,
            Rectangle2D view) {

        // work out the anchor point
        Rectangle2D f = DialPlot.rectangleByRadius(frame, this.radius,
                this.radius);
        Arc2D arc = new Arc2D.Double(f, this.angle, 0.0, Arc2D.OPEN);
        Point2D pt = arc.getStartPoint();

        // the indicator bounds is calculated from the templateValue (which
        // determines the minimum size), the maxTemplateValue (which, if
        // specified, provides a maximum size) and the actual value
        FontMetrics fm = g2.getFontMetrics(this.font);
        double value = plot.getValue(this.datasetIndex);
        String valueStr = this.formatter.format(value);
        Rectangle2D valueBounds = TextUtils.getTextBounds(valueStr, g2, fm);

        // calculate the bounds of the template value
        String s = this.formatter.format(this.templateValue);
        Rectangle2D tb = TextUtils.getTextBounds(s, g2, fm);
        double minW = tb.getWidth();
        double minH = tb.getHeight();

        double maxW = Double.MAX_VALUE;
        double maxH = Double.MAX_VALUE;
        if (this.maxTemplateValue != null) {
            s = this.formatter.format(this.maxTemplateValue);
            tb = TextUtils.getTextBounds(s, g2, fm);
            maxW = Math.max(tb.getWidth(), minW);
            maxH = Math.max(tb.getHeight(), minH);
        }
        double w = fixToRange(valueBounds.getWidth(), minW, maxW);
        double h = fixToRange(valueBounds.getHeight(), minH, maxH);

        // align this rectangle to the frameAnchor
        Rectangle2D bounds = RectangleAnchor.createRectangle(new Size2D(w, h),
                pt.getX(), pt.getY(), this.frameAnchor);

        // add the insets
        Rectangle2D fb = this.insets.createOutsetRectangle(bounds);

        // draw the background
        g2.setPaint(this.backgroundPaint);
        g2.fill(fb);

        // draw the border
        g2.setStroke(this.outlineStroke);
        g2.setPaint(this.outlinePaint);
        g2.draw(fb);

        // now find the text anchor point
        Shape savedClip = g2.getClip();
        g2.clip(fb);

        Point2D pt2 = this.valueAnchor.getAnchorPoint(bounds);
        g2.setPaint(this.paint);
        g2.setFont(this.font);
        TextUtils.drawAlignedString(valueStr, g2, (float) pt2.getX(),
                (float) pt2.getY(), this.textAnchor);
        g2.setClip(savedClip);

    }
```

### Metode B — `PolarPlot.drawCornerTextItems`
- **Lokasi**: `src/main/java/org/jfree/chart/plot/PolarPlot.java:1312-1342` (`28` baris efektif)
- **Signature**: `protected void drawCornerTextItems(Graphics2D g2, Rectangle2D area)`

```java
    protected void drawCornerTextItems(Graphics2D g2, Rectangle2D area) {
        if (this.cornerTextItems.isEmpty()) {
            return;
        }

        g2.setColor(Color.BLACK);
        double width = 0.0;
        double height = 0.0;
        for (String msg : this.cornerTextItems) {
            FontMetrics fm = g2.getFontMetrics();
            Rectangle2D bounds = TextUtils.getTextBounds(msg, g2, fm);
            width = Math.max(width, bounds.getWidth());
            height += bounds.getHeight();
        }

        double xadj = ANNOTATION_MARGIN * 2.0;
        double yadj = ANNOTATION_MARGIN;
        width += xadj;
        height += yadj;

        double x = area.getMaxX() - width;
        double y = area.getMaxY() - height;
        g2.drawRect((int) x, (int) y, (int) width, (int) height);
        x += ANNOTATION_MARGIN;
        for (String msg : this.cornerTextItems) {
            Rectangle2D bounds = TextUtils.getTextBounds(msg, g2,
                    g2.getFontMetrics());
            y += bounds.getHeight();
            g2.drawString(msg, (int) x, (int) y);
        }
    }
```

---

## Rank #44 — Stage-1 Pair #384 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.978514** (`prob_ab=0.993385`, `prob_ba=0.963643`) |
| `prob_diff` | `0.029741` |
| `semantic_sim` (Stage-1) | `0.6076` |
| `token_jaccard` (Type-2) | `0.4907` |
| `token_seq_ratio` (Type-2) | `0.4083` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `ChartPanel.doSaveAs`
- **Lokasi**: `src/main/java/org/jfree/chart/swing/ChartPanel.java:2461-2485` (`24` baris efektif)
- **Signature**: `public void doSaveAs(int w, int h) throws IOException`

```java
    public void doSaveAs(int w, int h) throws IOException {
        JFileChooser fileChooser = new JFileChooser();
        fileChooser.setCurrentDirectory(this.defaultDirectoryForSaveAs);
        FileNameExtensionFilter filter = new FileNameExtensionFilter(
                    localizationResources.getString("PNG_Image_Files"), "png");
        fileChooser.addChoosableFileFilter(filter);
        fileChooser.setFileFilter(filter);

        int option = fileChooser.showSaveDialog(this);
        if (option == JFileChooser.APPROVE_OPTION) {
            String filename = fileChooser.getSelectedFile().getPath();
            if (isEnforceFileExtensions()) {
                if (!filename.endsWith(".png")) {
                    filename = filename + ".png";
                }
            }
            if (w <= 0) {
            	w = getWidth();
            }
            if (h <= 0) {
            	h = getHeight();
            }
            ChartUtils.saveChartAsPNG(new File(filename), this.chart, w, h);
        }
    }
```

### Metode B — `DefaultTitleEditor.attemptFontSelection`
- **Lokasi**: `src/main/java/org/jfree/chart/swing/editor/DefaultTitleEditor.java:216-231` (`14` baris efektif)
- **Signature**: `public void attemptFontSelection()`

```java
    public void attemptFontSelection() {

        FontChooserPanel panel = new FontChooserPanel(this.titleFont);
        int result =
            JOptionPane.showConfirmDialog(
                this, panel, localizationResources.getString("Font_Selection"),
                JOptionPane.OK_CANCEL_OPTION, JOptionPane.PLAIN_MESSAGE
            );

        if (result == JOptionPane.OK_OPTION) {
            this.titleFont = panel.getSelectedFont();
            this.fontfield.setText(
                this.titleFont.getFontName() + " " + this.titleFont.getSize()
            );
        }
    }
```

---

## Rank #45 — Stage-1 Pair #6 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.978104** (`prob_ab=0.981076`, `prob_ba=0.975131`) |
| `prob_diff` | `0.005946` |
| `semantic_sim` (Stage-1) | `0.8302` |
| `token_jaccard` (Type-2) | `0.4724` |
| `token_seq_ratio` (Type-2) | `0.2784` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `CategoryPointerAnnotation.draw`
- **Lokasi**: `src/main/java/org/jfree/chart/annotations/CategoryPointerAnnotation.java:358-420` (`52` baris efektif)
- **Signature**: `@Override public void draw(Graphics2D g2, CategoryPlot plot, Rectangle2D dataArea, CategoryAxis domainAxis, ValueAxis rangeAxis)`

```java
    @Override
    public void draw(Graphics2D g2, CategoryPlot plot, Rectangle2D dataArea,
            CategoryAxis domainAxis, ValueAxis rangeAxis) {

        PlotOrientation orientation = plot.getOrientation();
        RectangleEdge domainEdge = Plot.resolveDomainAxisLocation(
                plot.getDomainAxisLocation(), orientation);
        RectangleEdge rangeEdge = Plot.resolveRangeAxisLocation(
                plot.getRangeAxisLocation(), orientation);
        CategoryDataset dataset = plot.getDataset();
        int catIndex = dataset.getColumnIndex(getCategory());
        int catCount = dataset.getColumnCount();
        double j2DX = domainAxis.getCategoryMiddle(catIndex, catCount,
                dataArea, domainEdge);
        double j2DY = rangeAxis.valueToJava2D(getValue(), dataArea, rangeEdge);
        if (orientation == PlotOrientation.HORIZONTAL) {
            double temp = j2DX;
            j2DX = j2DY;
            j2DY = temp;
        }
        double startX = j2DX + Math.cos(this.angle) * this.baseRadius;
        double startY = j2DY + Math.sin(this.angle) * this.baseRadius;

        double endX = j2DX + Math.cos(this.angle) * this.tipRadius;
        double endY = j2DY + Math.sin(this.angle) * this.tipRadius;

        double arrowBaseX = endX + Math.cos(this.angle) * this.arrowLength;
        double arrowBaseY = endY + Math.sin(this.angle) * this.arrowLength;

        double arrowLeftX = arrowBaseX
            + Math.cos(this.angle + Math.PI / 2.0) * this.arrowWidth;
        double arrowLeftY = arrowBaseY
            + Math.sin(this.angle + Math.PI / 2.0) * this.arrowWidth;

        double arrowRightX = arrowBaseX
            - Math.cos(this.angle + Math.PI / 2.0) * this.arrowWidth;
        double arrowRightY = arrowBaseY
            - Math.sin(this.angle + Math.PI / 2.0) * this.arrowWidth;

        GeneralPath arrow = new GeneralPath();
        arrow.moveTo((float) endX, (float) endY);
        arrow.lineTo((float) arrowLeftX, (float) arrowLeftY);
        arrow.lineTo((float) arrowRightX, (float) arrowRightY);
        arrow.closePath();

        g2.setStroke(this.arrowStroke);
        g2.setPaint(this.arrowPaint);
        Line2D line = new Line2D.Double(startX, startY, arrowBaseX, arrowBaseY);
        g2.draw(line);
        g2.fill(arrow);

        // draw the label
        g2.setFont(getFont());
        g2.setPaint(getPaint());
        double labelX = j2DX
            + Math.cos(this.angle) * (this.baseRadius + this.labelOffset);
        double labelY = j2DY
            + Math.sin(this.angle) * (this.baseRadius + this.labelOffset);
        /* Rectangle2D hotspot = */ TextUtils.drawAlignedString(getText(),
                g2, (float) labelX, (float) labelY, getTextAnchor());
        // TODO: implement the entity for the annotation

    }
```

### Metode B — `DeviationStepRenderer.drawPrimaryLineAsPath`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/DeviationStepRenderer.java:241-287` (`40` baris efektif)
- **Signature**: `protected void drawPrimaryLineAsPath(XYItemRendererState state, Graphics2D g2, XYPlot plot, XYDataset dataset, int pass, int series, int item, ValueAxis domainAxis, ValueAxis rangeAxis, Rectangle2D dataArea)`

```java
    protected void drawPrimaryLineAsPath(XYItemRendererState state,
                                         Graphics2D g2, XYPlot plot, XYDataset dataset, int pass,
                                         int series, int item, ValueAxis domainAxis, ValueAxis rangeAxis,
                                         Rectangle2D dataArea) {

        RectangleEdge xAxisLocation = plot.getDomainAxisEdge();
        RectangleEdge yAxisLocation = plot.getRangeAxisEdge();

        // get the data point...
        double x1 = dataset.getXValue(series, item);
        double y1 = dataset.getYValue(series, item);
        double transX1 = domainAxis.valueToJava2D(x1, dataArea, xAxisLocation);
        double transY1 = rangeAxis.valueToJava2D(y1, dataArea, yAxisLocation);

        XYLineAndShapeRenderer.State s = (XYLineAndShapeRenderer.State) state;
        // update path to reflect latest point
        if (!Double.isNaN(transX1) && !Double.isNaN(transY1)) {
            float x = (float) transX1;
            float y = (float) transY1;
            PlotOrientation orientation = plot.getOrientation();
            if (orientation == PlotOrientation.HORIZONTAL) {
                x = (float) transY1;
                y = (float) transX1;
            }
            if (s.isLastPointGood()) {
                if (item > 0) {
                    if (orientation == PlotOrientation.HORIZONTAL) {
                        s.seriesPath.lineTo(s.seriesPath.getCurrentPoint().getX(), y);
                    } else {
                        s.seriesPath.lineTo(x, s.seriesPath.getCurrentPoint().getY());
                    }
                }
                s.seriesPath.lineTo(x, y);
            }
            else {
                s.seriesPath.moveTo(x, y);
            }
            s.setLastPointGood(true);
        } else {
            s.setLastPointGood(false);
        }
        // if this is the last item, draw the path ...
        if (item == s.getLastItemIndex()) {
            // draw path
            drawFirstPassShape(g2, pass, series, item, s.seriesPath);
        }
    }
```

---

## Rank #46 — Stage-1 Pair #403 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.977492** (`prob_ab=0.968081`, `prob_ba=0.986904`) |
| `prob_diff` | `0.018823` |
| `semantic_sim` (Stage-1) | `0.6005` |
| `token_jaccard` (Type-2) | `0.4925` |
| `token_seq_ratio` (Type-2) | `0.3500` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `DefaultBoxAndWhiskerCategoryDataset.add`
- **Lokasi**: `src/main/java/org/jfree/data/statistics/DefaultBoxAndWhiskerCategoryDataset.java:128-176` (`41` baris efektif)
- **Signature**: `public void add(BoxAndWhiskerItem item, R rowKey, C columnKey)`

```java
    public void add(BoxAndWhiskerItem item, R rowKey, C columnKey) {

        this.data.addObject(item, rowKey, columnKey);

        // update cached min and max values
        int r = this.data.getRowIndex(rowKey);
        int c = this.data.getColumnIndex(columnKey);
        if ((this.maximumRangeValueRow == r && this.maximumRangeValueColumn
                == c) || (this.minimumRangeValueRow == r
                && this.minimumRangeValueColumn == c))  {
            updateBounds();
        }
        else {

            double minval = Double.NaN;
            if (item.getMinOutlier() != null) {
                minval = item.getMinOutlier().doubleValue();
            }
            double maxval = Double.NaN;
            if (item.getMaxOutlier() != null) {
                maxval = item.getMaxOutlier().doubleValue();
            }

            if (Double.isNaN(this.maximumRangeValue)) {
                this.maximumRangeValue = maxval;
                this.maximumRangeValueRow = r;
                this.maximumRangeValueColumn = c;
            }
            else if (maxval > this.maximumRangeValue) {
                this.maximumRangeValue = maxval;
                this.maximumRangeValueRow = r;
                this.maximumRangeValueColumn = c;
            }

            if (Double.isNaN(this.minimumRangeValue)) {
                this.minimumRangeValue = minval;
                this.minimumRangeValueRow = r;
                this.minimumRangeValueColumn = c;
            }
            else if (minval < this.minimumRangeValue) {
                this.minimumRangeValue = minval;
                this.minimumRangeValueRow = r;
                this.minimumRangeValueColumn = c;
            }
        }

        fireDatasetChanged();

    }
```

### Metode B — `TimeSeries.update`
- **Lokasi**: `src/main/java/org/jfree/data/time/TimeSeries.java:694-714` (`21` baris efektif)
- **Signature**: `public void update(int index, Number value)`

```java
    public void update(int index, Number value) {
        TimeSeriesDataItem item = this.data.get(index);
        boolean iterate = false;
        Number oldYN = item.getValue();
        if (oldYN != null) {
            double oldY = oldYN.doubleValue();
            if (!Double.isNaN(oldY)) {
                iterate = oldY <= this.minY || oldY >= this.maxY;
            }
        }
        item.setValue(value);
        if (iterate) {
            updateMinMaxYByIteration();
        }
        else if (value != null) {
            double yy = value.doubleValue();
            this.minY = minIgnoreNaN(this.minY, yy);
            this.maxY = maxIgnoreNaN(this.maxY, yy);
        }
        fireSeriesChanged();
    }
```

---

## Rank #47 — Stage-1 Pair #302 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.976539** (`prob_ab=0.971483`, `prob_ba=0.981595`) |
| `prob_diff` | `0.010112` |
| `semantic_sim` (Stage-1) | `0.6348` |
| `token_jaccard` (Type-2) | `0.3644` |
| `token_seq_ratio` (Type-2) | `0.2329` |
| `scope` | `same_package` |
| `return_type` | `Size2D` |

### Metode A — `BorderArrangement.arrangeFF`
- **Lokasi**: `src/main/java/org/jfree/chart/block/BorderArrangement.java:412-479` (`67` baris efektif)
- **Signature**: `protected Size2D arrangeFF(BlockContainer container, Graphics2D g2, RectangleConstraint constraint)`

```java
    protected Size2D arrangeFF(BlockContainer container, Graphics2D g2,
                               RectangleConstraint constraint) {
        double[] w = new double[5];
        double[] h = new double[5];
        w[0] = constraint.getWidth();
        if (this.topBlock != null) {
            RectangleConstraint c1 = new RectangleConstraint(w[0], null,
                    LengthConstraintType.FIXED, 0.0,
                    new Range(0.0, constraint.getHeight()),
                    LengthConstraintType.RANGE);
            Size2D size = this.topBlock.arrange(g2, c1);
            h[0] = size.height;
        }
        w[1] = w[0];
        if (this.bottomBlock != null) {
            RectangleConstraint c2 = new RectangleConstraint(w[0], null,
                    LengthConstraintType.FIXED, 0.0, new Range(0.0,
                    constraint.getHeight() - h[0]), LengthConstraintType.RANGE);
            Size2D size = this.bottomBlock.arrange(g2, c2);
            h[1] = size.height;
        }
        h[2] = constraint.getHeight() - h[1] - h[0];
        if (this.leftBlock != null) {
            RectangleConstraint c3 = new RectangleConstraint(0.0,
                    new Range(0.0, constraint.getWidth()),
                    LengthConstraintType.RANGE, h[2], null,
                    LengthConstraintType.FIXED);
            Size2D size = this.leftBlock.arrange(g2, c3);
            w[2] = size.width;
        }
        h[3] = h[2];
        if (this.rightBlock != null) {
            RectangleConstraint c4 = new RectangleConstraint(0.0,
                    new Range(0.0, Math.max(constraint.getWidth() - w[2], 0.0)),
                    LengthConstraintType.RANGE, h[2], null,
                    LengthConstraintType.FIXED);
            Size2D size = this.rightBlock.arrange(g2, c4);
            w[3] = size.width;
        }
        h[4] = h[2];
        w[4] = constraint.getWidth() - w[3] - w[2];
        RectangleConstraint c5 = new RectangleConstraint(w[4], h[4]);
        if (this.centerBlock != null) {
            this.centerBlock.arrange(g2, c5);
        }

        if (this.topBlock != null) {
            this.topBlock.setBounds(new Rectangle2D.Double(0.0, 0.0, w[0],
                    h[0]));
        }
        if (this.bottomBlock != null) {
            this.bottomBlock.setBounds(new Rectangle2D.Double(0.0, h[0] + h[2],
                    w[1], h[1]));
        }
        if (this.leftBlock != null) {
            this.leftBlock.setBounds(new Rectangle2D.Double(0.0, h[0], w[2],
                    h[2]));
        }
        if (this.rightBlock != null) {
            this.rightBlock.setBounds(new Rectangle2D.Double(w[2] + w[4], h[0],
                    w[3], h[3]));
        }
        if (this.centerBlock != null) {
            this.centerBlock.setBounds(new Rectangle2D.Double(w[2], h[0], w[4],
                    h[4]));
        }
        return new Size2D(constraint.getWidth(), constraint.getHeight());
    }
```

### Metode B — `FlowArrangement.arrangeNN`
- **Lokasi**: `src/main/java/org/jfree/chart/block/FlowArrangement.java:348-385` (`35` baris efektif)
- **Signature**: `protected Size2D arrangeNN(BlockContainer container, Graphics2D g2)`

```java
    protected Size2D arrangeNN(BlockContainer container, Graphics2D g2) {
        double x = 0.0;
        double width = 0.0;
        double maxHeight = 0.0;
        List<Block> blocks = container.getBlocks();
        int blockCount = blocks.size();
        if (blockCount > 0) {
            Size2D[] sizes = new Size2D[blocks.size()];
            for (int i = 0; i < blocks.size(); i++) {
                Block block = blocks.get(i);
                sizes[i] = block.arrange(g2, RectangleConstraint.NONE);
                width = width + sizes[i].getWidth();
                maxHeight = Math.max(sizes[i].height, maxHeight);
                block.setBounds(
                    new Rectangle2D.Double(
                        x, 0.0, sizes[i].width, sizes[i].height
                    )
                );
                x = x + sizes[i].width + this.horizontalGap;
            }
            if (blockCount > 1) {
                width = width + this.horizontalGap * (blockCount - 1);
            }
            if (this.verticalAlignment != VerticalAlignment.TOP) {
                for (int i = 0; i < blocks.size(); i++) {
                    //Block b = (Block) blocks.get(i);
                    if (this.verticalAlignment == VerticalAlignment.CENTER) {
                        //TODO: shift block down by half
                    }
                    else if (this.verticalAlignment
                            == VerticalAlignment.BOTTOM) {
                        //TODO: shift block down to bottom
                    }
                }
            }
        }
        return new Size2D(width, maxHeight);
    }
```

---

## Rank #48 — Stage-1 Pair #230 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.975867** (`prob_ab=0.976580`, `prob_ba=0.975155`) |
| `prob_diff` | `0.001426` |
| `semantic_sim` (Stage-1) | `0.6564` |
| `token_jaccard` (Type-2) | `0.4877` |
| `token_seq_ratio` (Type-2) | `0.3907` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `SerialUtils.writeAttributedString`
- **Lokasi**: `src/main/java/org/jfree/chart/internal/SerialUtils.java:527-570` (`28` baris efektif)
- **Signature**: `public static void writeAttributedString(AttributedString as, ObjectOutputStream stream) throws IOException`

```java
    public static void writeAttributedString(AttributedString as,
            ObjectOutputStream stream) throws IOException {

        Args.nullNotPermitted(stream, "stream");
        if (as != null) {
            stream.writeBoolean(false);
            AttributedCharacterIterator aci = as.getIterator();
            // build a plain string from aci
            // then write the string
            StringBuffer plainStr = new StringBuffer();
            char current = aci.first();
            while (current != CharacterIterator.DONE) {
                plainStr = plainStr.append(current);
                current = aci.next();
            }
            stream.writeObject(plainStr.toString());

            // then write the attributes and limits for each run
            current = aci.first();
            int begin = aci.getBeginIndex();
            while (current != CharacterIterator.DONE) {
                // write the current character - when the reader sees that this
                // is not CharacterIterator.DONE, it will know to read the
                // run limits and attributes
                stream.writeChar(current);

                // now write the limit, adjusted as if beginIndex is zero
                int limit = aci.getRunLimit();
                stream.writeInt(limit - begin);

                // now write the attribute set
                Map atts = new HashMap(aci.getAttributes());
                stream.writeObject(atts);
                current = aci.setIndex(limit);
            }
            // write a character that signals to the reader that all runs
            // are done...
            stream.writeChar(CharacterIterator.DONE);
        } else {
            // write a flag that indicates a null
            stream.writeBoolean(true);
        }

    }
```

### Metode B — `JSONArray.writeJSONString`
- **Lokasi**: `src/main/java/org/jfree/data/json/impl/JSONArray.java:66-92` (`25` baris efektif)
- **Signature**: `public static void writeJSONString(List list, Writer out) throws IOException`

```java
    public static void writeJSONString(List list, Writer out) 
            throws IOException {
        if (list == null) {
            out.write("null");
            return;
        }
        
        boolean first = true;
        Iterator iter = list.iterator();
        out.write('[');
        while (iter.hasNext()) {
            if (first) {
                first = false;
            }
            else {
                out.write(',');
            }
            
            Object value = iter.next();
            if (value == null) {
                out.write("null");
                continue;
            }
            JSONValue.writeJSONString(value, out);
        }
        out.write(']');
    }
```

---

## Rank #49 — Stage-1 Pair #200 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.975268** (`prob_ab=0.977500`, `prob_ba=0.973037`) |
| `prob_diff` | `0.004463` |
| `semantic_sim` (Stage-1) | `0.6699` |
| `token_jaccard` (Type-2) | `0.4043` |
| `token_seq_ratio` (Type-2) | `0.4069` |
| `scope` | `cross_package` |
| `return_type` | `Rectangle2D` |

### Metode A — `RectangleAnchor.createRectangle`
- **Lokasi**: `src/main/java/org/jfree/chart/api/RectangleAnchor.java:123-165` (`43` baris efektif)
- **Signature**: `public static Rectangle2D createRectangle(Size2D dimensions, double anchorX, double anchorY, RectangleAnchor anchor)`

```java
    public static Rectangle2D createRectangle(Size2D dimensions, 
            double anchorX, double anchorY, RectangleAnchor anchor) {
        Args.nullNotPermitted(dimensions, "dimensions");
        Args.nullNotPermitted(anchor, "anchor");
        Rectangle2D result = null;
        double w = dimensions.getWidth();
        double h = dimensions.getHeight();
        switch (anchor) {
            case CENTER:
                result = new Rectangle2D.Double(anchorX - w / 2.0,
                        anchorY - h / 2.0, w, h);
                break;
            case TOP:
                result = new Rectangle2D.Double(anchorX - w / 2.0, anchorY, w, h);
                break;
            case BOTTOM:
                result = new Rectangle2D.Double(anchorX - w / 2.0, anchorY - h,
                        w, h);
                break;
            case LEFT:
                result = new Rectangle2D.Double(anchorX, anchorY - h / 2.0, w, h);
                break;
            case RIGHT:
                result = new Rectangle2D.Double(anchorX - w, anchorY - h / 2.0,
                        w, h);
                break;
            case TOP_LEFT:
                result = new Rectangle2D.Double(anchorX, anchorY, w, h);
                break;
            case TOP_RIGHT:
                result = new Rectangle2D.Double(anchorX - w, anchorY, w, h);
                break;
            case BOTTOM_LEFT:
                result = new Rectangle2D.Double(anchorX, anchorY - h, w, h);
                break;
            case BOTTOM_RIGHT:
                result = new Rectangle2D.Double(anchorX - w, anchorY - h, w, h);
                break;
            default:
                break;
        }
        return result;
    }
```

### Metode B — `AxisSpace.reserved`
- **Lokasi**: `src/main/java/org/jfree/chart/axis/AxisSpace.java:269-294` (`26` baris efektif)
- **Signature**: `public Rectangle2D reserved(Rectangle2D area, RectangleEdge edge)`

```java
    public Rectangle2D reserved(Rectangle2D area, RectangleEdge edge) {
        Rectangle2D result = null;
        if (edge == RectangleEdge.TOP) {
            result = new Rectangle2D.Double(
                area.getX(), area.getY(), area.getWidth(), this.top
            );
        }
        else if (edge == RectangleEdge.BOTTOM) {
            result = new Rectangle2D.Double(
                area.getX(), area.getMaxY() - this.top,
                area.getWidth(), this.bottom
            );
        }
        else if (edge == RectangleEdge.LEFT) {
            result = new Rectangle2D.Double(
                area.getX(), area.getY(), this.left, area.getHeight()
            );
        }
        else if (edge == RectangleEdge.RIGHT) {
            result = new Rectangle2D.Double(
                area.getMaxX() - this.right, area.getY(),
                this.right, area.getHeight()
            );
        }
        return result;
    }
```

---

## Rank #50 — Stage-1 Pair #390 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.974218** (`prob_ab=0.990642`, `prob_ba=0.957794`) |
| `prob_diff` | `0.032848` |
| `semantic_sim` (Stage-1) | `0.6060` |
| `token_jaccard` (Type-2) | `0.3544` |
| `token_seq_ratio` (Type-2) | `0.4673` |
| `scope` | `same_package` |
| `return_type` | `RegularTimePeriod` |

### Metode A — `Hour.previous`
- **Lokasi**: `src/main/java/org/jfree/data/time/Hour.java:263-279` (`17` baris efektif)
- **Signature**: `@Override public RegularTimePeriod previous()`

```java
    @Override
    public RegularTimePeriod previous() {
        Hour result;
        if (this.hour != FIRST_HOUR_IN_DAY) {
            result = new Hour(this.hour - 1, this.day);
        }
        else { // we are at the first hour in the day...
            Day prevDay = (Day) this.day.previous();
            if (prevDay != null) {
                result = new Hour(LAST_HOUR_IN_DAY, prevDay);
            }
            else {
                result = null;
            }
        }
        return result;
    }
```

### Metode B — `Year.next`
- **Lokasi**: `src/main/java/org/jfree/data/time/Year.java:230-238` (`9` baris efektif)
- **Signature**: `@Override public RegularTimePeriod next()`

```java
    @Override
    public RegularTimePeriod next() {
        if (this.year < Year.MAXIMUM_YEAR) {
            return new Year(this.year + 1);
        }
        else {
            return null;
        }
    }
```

---

## Rank #51 — Stage-1 Pair #40 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.973182** (`prob_ab=0.977714`, `prob_ba=0.968649`) |
| `prob_diff` | `0.009065` |
| `semantic_sim` (Stage-1) | `0.7704` |
| `token_jaccard` (Type-2) | `0.4073` |
| `token_seq_ratio` (Type-2) | `0.2946` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `CategoryPointerAnnotation.draw`
- **Lokasi**: `src/main/java/org/jfree/chart/annotations/CategoryPointerAnnotation.java:358-420` (`52` baris efektif)
- **Signature**: `@Override public void draw(Graphics2D g2, CategoryPlot plot, Rectangle2D dataArea, CategoryAxis domainAxis, ValueAxis rangeAxis)`

```java
    @Override
    public void draw(Graphics2D g2, CategoryPlot plot, Rectangle2D dataArea,
            CategoryAxis domainAxis, ValueAxis rangeAxis) {

        PlotOrientation orientation = plot.getOrientation();
        RectangleEdge domainEdge = Plot.resolveDomainAxisLocation(
                plot.getDomainAxisLocation(), orientation);
        RectangleEdge rangeEdge = Plot.resolveRangeAxisLocation(
                plot.getRangeAxisLocation(), orientation);
        CategoryDataset dataset = plot.getDataset();
        int catIndex = dataset.getColumnIndex(getCategory());
        int catCount = dataset.getColumnCount();
        double j2DX = domainAxis.getCategoryMiddle(catIndex, catCount,
                dataArea, domainEdge);
        double j2DY = rangeAxis.valueToJava2D(getValue(), dataArea, rangeEdge);
        if (orientation == PlotOrientation.HORIZONTAL) {
            double temp = j2DX;
            j2DX = j2DY;
            j2DY = temp;
        }
        double startX = j2DX + Math.cos(this.angle) * this.baseRadius;
        double startY = j2DY + Math.sin(this.angle) * this.baseRadius;

        double endX = j2DX + Math.cos(this.angle) * this.tipRadius;
        double endY = j2DY + Math.sin(this.angle) * this.tipRadius;

        double arrowBaseX = endX + Math.cos(this.angle) * this.arrowLength;
        double arrowBaseY = endY + Math.sin(this.angle) * this.arrowLength;

        double arrowLeftX = arrowBaseX
            + Math.cos(this.angle + Math.PI / 2.0) * this.arrowWidth;
        double arrowLeftY = arrowBaseY
            + Math.sin(this.angle + Math.PI / 2.0) * this.arrowWidth;

        double arrowRightX = arrowBaseX
            - Math.cos(this.angle + Math.PI / 2.0) * this.arrowWidth;
        double arrowRightY = arrowBaseY
            - Math.sin(this.angle + Math.PI / 2.0) * this.arrowWidth;

        GeneralPath arrow = new GeneralPath();
        arrow.moveTo((float) endX, (float) endY);
        arrow.lineTo((float) arrowLeftX, (float) arrowLeftY);
        arrow.lineTo((float) arrowRightX, (float) arrowRightY);
        arrow.closePath();

        g2.setStroke(this.arrowStroke);
        g2.setPaint(this.arrowPaint);
        Line2D line = new Line2D.Double(startX, startY, arrowBaseX, arrowBaseY);
        g2.draw(line);
        g2.fill(arrow);

        // draw the label
        g2.setFont(getFont());
        g2.setPaint(getPaint());
        double labelX = j2DX
            + Math.cos(this.angle) * (this.baseRadius + this.labelOffset);
        double labelY = j2DY
            + Math.sin(this.angle) * (this.baseRadius + this.labelOffset);
        /* Rectangle2D hotspot = */ TextUtils.drawAlignedString(getText(),
                g2, (float) labelX, (float) labelY, getTextAnchor());
        // TODO: implement the entity for the annotation

    }
```

### Metode B — `XYDotRenderer.drawItem`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/XYDotRenderer.java:197-237` (`34` baris efektif)
- **Signature**: `@Override public void drawItem(Graphics2D g2, XYItemRendererState state, Rectangle2D dataArea, PlotRenderingInfo info, XYPlot plot, ValueAxis domainAxis, ValueAxis rangeAxis, XYDataset dataset, int series, int item, CrosshairState crosshairState, int pass)`

```java
    @Override
    public void drawItem(Graphics2D g2, XYItemRendererState state,
            Rectangle2D dataArea, PlotRenderingInfo info, XYPlot plot,
            ValueAxis domainAxis, ValueAxis rangeAxis, XYDataset dataset,
            int series, int item, CrosshairState crosshairState, int pass) {

        // do nothing if item is not visible
        if (!getItemVisible(series, item)) {
            return;
        }

        // get the data point...
        double x = dataset.getXValue(series, item);
        double y = dataset.getYValue(series, item);
        double adjx = (this.dotWidth - 1) / 2.0;
        double adjy = (this.dotHeight - 1) / 2.0;
        if (!Double.isNaN(y)) {
            RectangleEdge xAxisLocation = plot.getDomainAxisEdge();
            RectangleEdge yAxisLocation = plot.getRangeAxisEdge();
            double transX = domainAxis.valueToJava2D(x, dataArea,
                    xAxisLocation) - adjx;
            double transY = rangeAxis.valueToJava2D(y, dataArea, yAxisLocation)
                    - adjy;

            g2.setPaint(getItemPaint(series, item));
            PlotOrientation orientation = plot.getOrientation();
            if (orientation == PlotOrientation.HORIZONTAL) {
                g2.fillRect((int) transY, (int) transX, this.dotHeight,
                        this.dotWidth);
            }
            else if (orientation == PlotOrientation.VERTICAL) {
                g2.fillRect((int) transX, (int) transY, this.dotWidth,
                        this.dotHeight);
            }

            int datasetIndex = plot.indexOf(dataset);
            updateCrosshairValues(crosshairState, x, y, datasetIndex,
                    transX, transY, orientation);
        }

    }
```

---

## Rank #52 — Stage-1 Pair #340 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.972316** (`prob_ab=0.967349`, `prob_ba=0.977284`) |
| `prob_diff` | `0.009936` |
| `semantic_sim` (Stage-1) | `0.6237` |
| `token_jaccard` (Type-2) | `0.3890` |
| `token_seq_ratio` (Type-2) | `0.3196` |
| `scope` | `cross_package` |
| `return_type` | `Size2D` |

### Metode A — `BorderArrangement.arrangeFN`
- **Lokasi**: `src/main/java/org/jfree/chart/block/BorderArrangement.java:268-317` (`48` baris efektif)
- **Signature**: `protected Size2D arrangeFN(BlockContainer container, Graphics2D g2, double width)`

```java
    protected Size2D arrangeFN(BlockContainer container, Graphics2D g2,
                               double width) {
        double[] w = new double[5];
        double[] h = new double[5];
        RectangleConstraint c1 = new RectangleConstraint(width, null,
                LengthConstraintType.FIXED, 0.0, null,
                LengthConstraintType.NONE);
        if (this.topBlock != null) {
            Size2D size = this.topBlock.arrange(g2, c1);
            w[0] = size.width;
            h[0] = size.height;
        }
        if (this.bottomBlock != null) {
            Size2D size = this.bottomBlock.arrange(g2, c1);
            w[1] = size.width;
            h[1] = size.height;
        }
        RectangleConstraint c2 = new RectangleConstraint(0.0,
                new Range(0.0, width), LengthConstraintType.RANGE,
                0.0, null, LengthConstraintType.NONE);
        if (this.leftBlock != null) {
            Size2D size = this.leftBlock.arrange(g2, c2);
            w[2] = size.width;
            h[2] = size.height;
        }
        if (this.rightBlock != null) {
            double maxW = Math.max(width - w[2], 0.0);
            RectangleConstraint c3 = new RectangleConstraint(0.0,
                    new Range(Math.min(w[2], maxW), maxW),
                    LengthConstraintType.RANGE, 0.0, null,
                    LengthConstraintType.NONE);
            Size2D size = this.rightBlock.arrange(g2, c3);
            w[3] = size.width;
            h[3] = size.height;
        }

        h[2] = Math.max(h[2], h[3]);
        h[3] = h[2];

        if (this.centerBlock != null) {
            RectangleConstraint c4 = new RectangleConstraint(width - w[2]
                    - w[3], null, LengthConstraintType.FIXED, 0.0, null,
                    LengthConstraintType.NONE);
            Size2D size = this.centerBlock.arrange(g2, c4);
            w[4] = size.width;
            h[4] = size.height;
        }
        double height = h[0] + h[1] + Math.max(h[2], Math.max(h[3], h[4]));
        return arrange(container, g2, new RectangleConstraint(width, height));
    }
```

### Metode B — `PaintScaleLegend.arrangeRR`
- **Lokasi**: `src/main/java/org/jfree/chart/legend/PaintScaleLegend.java:459-488` (`24` baris efektif)
- **Signature**: `protected Size2D arrangeRR(Graphics2D g2, Range widthRange, Range heightRange)`

```java
    protected Size2D arrangeRR(Graphics2D g2, Range widthRange,
            Range heightRange) {

        RectangleEdge position = getPosition();
        if (position == RectangleEdge.TOP || position == RectangleEdge.BOTTOM) {


            float maxWidth = (float) widthRange.getUpperBound();

            // determine the space required for the axis
            AxisSpace space = this.axis.reserveSpace(g2, null,
                    new Rectangle2D.Double(0, 0, maxWidth, 100),
                    RectangleEdge.BOTTOM, null);

            return new Size2D(maxWidth, this.stripWidth + this.axisOffset
                    + space.getTop() + space.getBottom());
        }
        else if (position == RectangleEdge.LEFT || position
                == RectangleEdge.RIGHT) {
            float maxHeight = (float) heightRange.getUpperBound();
            AxisSpace space = this.axis.reserveSpace(g2, null,
                    new Rectangle2D.Double(0, 0, 100, maxHeight),
                    RectangleEdge.RIGHT, null);
            return new Size2D(this.stripWidth + this.axisOffset
                    + space.getLeft() + space.getRight(), maxHeight);
        }
        else {
            throw new RuntimeException("Unrecognised position.");
        }
    }
```

---

## Rank #53 — Stage-1 Pair #321 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.972107** (`prob_ab=0.962321`, `prob_ba=0.981893`) |
| `prob_diff` | `0.019572` |
| `semantic_sim` (Stage-1) | `0.6281` |
| `token_jaccard` (Type-2) | `0.3644` |
| `token_seq_ratio` (Type-2) | `0.2650` |
| `scope` | `same_package` |
| `return_type` | `Size2D` |

### Metode A — `BorderArrangement.arrangeFF`
- **Lokasi**: `src/main/java/org/jfree/chart/block/BorderArrangement.java:412-479` (`67` baris efektif)
- **Signature**: `protected Size2D arrangeFF(BlockContainer container, Graphics2D g2, RectangleConstraint constraint)`

```java
    protected Size2D arrangeFF(BlockContainer container, Graphics2D g2,
                               RectangleConstraint constraint) {
        double[] w = new double[5];
        double[] h = new double[5];
        w[0] = constraint.getWidth();
        if (this.topBlock != null) {
            RectangleConstraint c1 = new RectangleConstraint(w[0], null,
                    LengthConstraintType.FIXED, 0.0,
                    new Range(0.0, constraint.getHeight()),
                    LengthConstraintType.RANGE);
            Size2D size = this.topBlock.arrange(g2, c1);
            h[0] = size.height;
        }
        w[1] = w[0];
        if (this.bottomBlock != null) {
            RectangleConstraint c2 = new RectangleConstraint(w[0], null,
                    LengthConstraintType.FIXED, 0.0, new Range(0.0,
                    constraint.getHeight() - h[0]), LengthConstraintType.RANGE);
            Size2D size = this.bottomBlock.arrange(g2, c2);
            h[1] = size.height;
        }
        h[2] = constraint.getHeight() - h[1] - h[0];
        if (this.leftBlock != null) {
            RectangleConstraint c3 = new RectangleConstraint(0.0,
                    new Range(0.0, constraint.getWidth()),
                    LengthConstraintType.RANGE, h[2], null,
                    LengthConstraintType.FIXED);
            Size2D size = this.leftBlock.arrange(g2, c3);
            w[2] = size.width;
        }
        h[3] = h[2];
        if (this.rightBlock != null) {
            RectangleConstraint c4 = new RectangleConstraint(0.0,
                    new Range(0.0, Math.max(constraint.getWidth() - w[2], 0.0)),
                    LengthConstraintType.RANGE, h[2], null,
                    LengthConstraintType.FIXED);
            Size2D size = this.rightBlock.arrange(g2, c4);
            w[3] = size.width;
        }
        h[4] = h[2];
        w[4] = constraint.getWidth() - w[3] - w[2];
        RectangleConstraint c5 = new RectangleConstraint(w[4], h[4]);
        if (this.centerBlock != null) {
            this.centerBlock.arrange(g2, c5);
        }

        if (this.topBlock != null) {
            this.topBlock.setBounds(new Rectangle2D.Double(0.0, 0.0, w[0],
                    h[0]));
        }
        if (this.bottomBlock != null) {
            this.bottomBlock.setBounds(new Rectangle2D.Double(0.0, h[0] + h[2],
                    w[1], h[1]));
        }
        if (this.leftBlock != null) {
            this.leftBlock.setBounds(new Rectangle2D.Double(0.0, h[0], w[2],
                    h[2]));
        }
        if (this.rightBlock != null) {
            this.rightBlock.setBounds(new Rectangle2D.Double(w[2] + w[4], h[0],
                    w[3], h[3]));
        }
        if (this.centerBlock != null) {
            this.centerBlock.setBounds(new Rectangle2D.Double(w[2], h[0], w[4],
                    h[4]));
        }
        return new Size2D(constraint.getWidth(), constraint.getHeight());
    }
```

### Metode B — `ColumnArrangement.arrangeNN`
- **Lokasi**: `src/main/java/org/jfree/chart/block/ColumnArrangement.java:304-342` (`36` baris efektif)
- **Signature**: `protected Size2D arrangeNN(BlockContainer container, Graphics2D g2)`

```java
    protected Size2D arrangeNN(BlockContainer container, Graphics2D g2) {
        double y = 0.0;
        double height = 0.0;
        double maxWidth = 0.0;
        List<Block> blocks = container.getBlocks();
        int blockCount = blocks.size();
        if (blockCount > 0) {
            Size2D[] sizes = new Size2D[blocks.size()];
            for (int i = 0; i < blocks.size(); i++) {
                Block block = blocks.get(i);
                sizes[i] = block.arrange(g2, RectangleConstraint.NONE);
                height = height + sizes[i].getHeight();
                maxWidth = Math.max(sizes[i].width, maxWidth);
                block.setBounds(
                    new Rectangle2D.Double(
                        0.0, y, sizes[i].width, sizes[i].height
                    )
                );
                y = y + sizes[i].height + this.verticalGap;
            }
            if (blockCount > 1) {
                height = height + this.verticalGap * (blockCount - 1);
            }
            if (this.horizontalAlignment != HorizontalAlignment.LEFT) {
                for (int i = 0; i < blocks.size(); i++) {
                    //Block b = (Block) blocks.get(i);
                    if (this.horizontalAlignment
                            == HorizontalAlignment.CENTER) {
                        //TODO: shift block right by half
                    }
                    else if (this.horizontalAlignment
                            == HorizontalAlignment.RIGHT) {
                        //TODO: shift block over to right
                    }
                }
            }
        }
        return new Size2D(maxWidth, height);
    }
```

---

## Rank #54 — Stage-1 Pair #381 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.972048** (`prob_ab=0.989830`, `prob_ba=0.954265`) |
| `prob_diff` | `0.035565` |
| `semantic_sim` (Stage-1) | `0.6079` |
| `token_jaccard` (Type-2) | `0.3544` |
| `token_seq_ratio` (Type-2) | `0.4673` |
| `scope` | `same_package` |
| `return_type` | `RegularTimePeriod` |

### Metode A — `Hour.next`
- **Lokasi**: `src/main/java/org/jfree/data/time/Hour.java:289-305` (`17` baris efektif)
- **Signature**: `@Override public RegularTimePeriod next()`

```java
    @Override
    public RegularTimePeriod next() {
        Hour result;
        if (this.hour != LAST_HOUR_IN_DAY) {
            result = new Hour(this.hour + 1, this.day);
        }
        else { // we are at the last hour in the day...
            Day nextDay = (Day) this.day.next();
            if (nextDay != null) {
                result = new Hour(FIRST_HOUR_IN_DAY, nextDay);
            }
            else {
                result = null;
            }
        }
        return result;
    }
```

### Metode B — `Year.previous`
- **Lokasi**: `src/main/java/org/jfree/data/time/Year.java:211-219` (`9` baris efektif)
- **Signature**: `@Override public RegularTimePeriod previous()`

```java
    @Override
    public RegularTimePeriod previous() {
        if (this.year > Year.MINIMUM_YEAR) {
            return new Year(this.year - 1);
        }
        else {
            return null;
        }
    }
```

---

## Rank #55 — Stage-1 Pair #38 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.971083** (`prob_ab=0.972125`, `prob_ba=0.970042`) |
| `prob_diff` | `0.002083` |
| `semantic_sim` (Stage-1) | `0.7712` |
| `token_jaccard` (Type-2) | `0.3800` |
| `token_seq_ratio` (Type-2) | `0.3057` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `CategoryPointerAnnotation.draw`
- **Lokasi**: `src/main/java/org/jfree/chart/annotations/CategoryPointerAnnotation.java:358-420` (`52` baris efektif)
- **Signature**: `@Override public void draw(Graphics2D g2, CategoryPlot plot, Rectangle2D dataArea, CategoryAxis domainAxis, ValueAxis rangeAxis)`

```java
    @Override
    public void draw(Graphics2D g2, CategoryPlot plot, Rectangle2D dataArea,
            CategoryAxis domainAxis, ValueAxis rangeAxis) {

        PlotOrientation orientation = plot.getOrientation();
        RectangleEdge domainEdge = Plot.resolveDomainAxisLocation(
                plot.getDomainAxisLocation(), orientation);
        RectangleEdge rangeEdge = Plot.resolveRangeAxisLocation(
                plot.getRangeAxisLocation(), orientation);
        CategoryDataset dataset = plot.getDataset();
        int catIndex = dataset.getColumnIndex(getCategory());
        int catCount = dataset.getColumnCount();
        double j2DX = domainAxis.getCategoryMiddle(catIndex, catCount,
                dataArea, domainEdge);
        double j2DY = rangeAxis.valueToJava2D(getValue(), dataArea, rangeEdge);
        if (orientation == PlotOrientation.HORIZONTAL) {
            double temp = j2DX;
            j2DX = j2DY;
            j2DY = temp;
        }
        double startX = j2DX + Math.cos(this.angle) * this.baseRadius;
        double startY = j2DY + Math.sin(this.angle) * this.baseRadius;

        double endX = j2DX + Math.cos(this.angle) * this.tipRadius;
        double endY = j2DY + Math.sin(this.angle) * this.tipRadius;

        double arrowBaseX = endX + Math.cos(this.angle) * this.arrowLength;
        double arrowBaseY = endY + Math.sin(this.angle) * this.arrowLength;

        double arrowLeftX = arrowBaseX
            + Math.cos(this.angle + Math.PI / 2.0) * this.arrowWidth;
        double arrowLeftY = arrowBaseY
            + Math.sin(this.angle + Math.PI / 2.0) * this.arrowWidth;

        double arrowRightX = arrowBaseX
            - Math.cos(this.angle + Math.PI / 2.0) * this.arrowWidth;
        double arrowRightY = arrowBaseY
            - Math.sin(this.angle + Math.PI / 2.0) * this.arrowWidth;

        GeneralPath arrow = new GeneralPath();
        arrow.moveTo((float) endX, (float) endY);
        arrow.lineTo((float) arrowLeftX, (float) arrowLeftY);
        arrow.lineTo((float) arrowRightX, (float) arrowRightY);
        arrow.closePath();

        g2.setStroke(this.arrowStroke);
        g2.setPaint(this.arrowPaint);
        Line2D line = new Line2D.Double(startX, startY, arrowBaseX, arrowBaseY);
        g2.draw(line);
        g2.fill(arrow);

        // draw the label
        g2.setFont(getFont());
        g2.setPaint(getPaint());
        double labelX = j2DX
            + Math.cos(this.angle) * (this.baseRadius + this.labelOffset);
        double labelY = j2DY
            + Math.sin(this.angle) * (this.baseRadius + this.labelOffset);
        /* Rectangle2D hotspot = */ TextUtils.drawAlignedString(getText(),
                g2, (float) labelX, (float) labelY, getTextAnchor());
        // TODO: implement the entity for the annotation

    }
```

### Metode B — `XYLineAndShapeRenderer.drawPrimaryLineAsPath`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/XYLineAndShapeRenderer.java:865-904` (`33` baris efektif)
- **Signature**: `protected void drawPrimaryLineAsPath(XYItemRendererState state, Graphics2D g2, XYPlot plot, XYDataset dataset, int pass, int series, int item, ValueAxis domainAxis, ValueAxis rangeAxis, Rectangle2D dataArea)`

```java
    protected void drawPrimaryLineAsPath(XYItemRendererState state,
            Graphics2D g2, XYPlot plot, XYDataset dataset, int pass,
            int series, int item, ValueAxis domainAxis, ValueAxis rangeAxis,
            Rectangle2D dataArea) {

        RectangleEdge xAxisLocation = plot.getDomainAxisEdge();
        RectangleEdge yAxisLocation = plot.getRangeAxisEdge();

        // get the data point...
        double x1 = dataset.getXValue(series, item);
        double y1 = dataset.getYValue(series, item);
        double transX1 = domainAxis.valueToJava2D(x1, dataArea, xAxisLocation);
        double transY1 = rangeAxis.valueToJava2D(y1, dataArea, yAxisLocation);

        State s = (State) state;
        // update path to reflect latest point
        if (!Double.isNaN(transX1) && !Double.isNaN(transY1)) {
            float x = (float) transX1;
            float y = (float) transY1;
            PlotOrientation orientation = plot.getOrientation();
            if (orientation == PlotOrientation.HORIZONTAL) {
                x = (float) transY1;
                y = (float) transX1;
            }
            if (s.isLastPointGood()) {
                s.seriesPath.lineTo(x, y);
            }
            else {
                s.seriesPath.moveTo(x, y);
            }
            s.setLastPointGood(true);
        } else {
            s.setLastPointGood(false);
        }
        // if this is the last item, draw the path ...
        if (item == s.getLastItemIndex()) {
            // draw path
            drawFirstPassShape(g2, pass, series, item, s.seriesPath);
        }
    }
```

---

## Rank #56 — Stage-1 Pair #24 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.970177** (`prob_ab=0.981507`, `prob_ba=0.958847`) |
| `prob_diff` | `0.022660` |
| `semantic_sim` (Stage-1) | `0.7870` |
| `token_jaccard` (Type-2) | `0.4127` |
| `token_seq_ratio` (Type-2) | `0.3305` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `XYPointerAnnotation.draw`
- **Lokasi**: `src/main/java/org/jfree/chart/annotations/XYPointerAnnotation.java:361-438` (`67` baris efektif)
- **Signature**: `@Override public void draw(Graphics2D g2, XYPlot plot, Rectangle2D dataArea, ValueAxis domainAxis, ValueAxis rangeAxis, int rendererIndex, PlotRenderingInfo info)`

```java
    @Override
    public void draw(Graphics2D g2, XYPlot plot, Rectangle2D dataArea,
            ValueAxis domainAxis, ValueAxis rangeAxis, int rendererIndex, 
            PlotRenderingInfo info) {

        PlotOrientation orientation = plot.getOrientation();
        RectangleEdge domainEdge = Plot.resolveDomainAxisLocation(
                plot.getDomainAxisLocation(), orientation);
        RectangleEdge rangeEdge = Plot.resolveRangeAxisLocation(
                plot.getRangeAxisLocation(), orientation);
        double j2DX = domainAxis.valueToJava2D(getX(), dataArea, domainEdge);
        double j2DY = rangeAxis.valueToJava2D(getY(), dataArea, rangeEdge);
        if (orientation == PlotOrientation.HORIZONTAL) {
            double temp = j2DX;
            j2DX = j2DY;
            j2DY = temp;
        }
        double startX = j2DX + Math.cos(this.angle) * this.baseRadius;
        double startY = j2DY + Math.sin(this.angle) * this.baseRadius;

        double endX = j2DX + Math.cos(this.angle) * this.tipRadius;
        double endY = j2DY + Math.sin(this.angle) * this.tipRadius;

        double arrowBaseX = endX + Math.cos(this.angle) * this.arrowLength;
        double arrowBaseY = endY + Math.sin(this.angle) * this.arrowLength;

        double arrowLeftX = arrowBaseX
                + Math.cos(this.angle + Math.PI / 2.0) * this.arrowWidth;
        double arrowLeftY = arrowBaseY
                + Math.sin(this.angle + Math.PI / 2.0) * this.arrowWidth;

        double arrowRightX = arrowBaseX
                - Math.cos(this.angle + Math.PI / 2.0) * this.arrowWidth;
        double arrowRightY = arrowBaseY
                - Math.sin(this.angle + Math.PI / 2.0) * this.arrowWidth;

        GeneralPath arrow = new GeneralPath();
        arrow.moveTo((float) endX, (float) endY);
        arrow.lineTo((float) arrowLeftX, (float) arrowLeftY);
        arrow.lineTo((float) arrowRightX, (float) arrowRightY);
        arrow.closePath();

        g2.setStroke(this.arrowStroke);
        g2.setPaint(this.arrowPaint);
        Line2D line = new Line2D.Double(startX, startY, arrowBaseX, arrowBaseY);
        g2.draw(line);
        g2.fill(arrow);

        // draw the label
        double labelX = j2DX + Math.cos(this.angle) * (this.baseRadius
                + this.labelOffset);
        double labelY = j2DY + Math.sin(this.angle) * (this.baseRadius
                + this.labelOffset);
        g2.setFont(getFont());
        Shape hotspot = TextUtils.calculateRotatedStringBounds(
                getText(), g2, (float) labelX, (float) labelY, getTextAnchor(),
                getRotationAngle(), getRotationAnchor());
        if (getBackgroundPaint() != null) {
            g2.setPaint(getBackgroundPaint());
            g2.fill(hotspot);
        }
        g2.setPaint(getPaint());
        TextUtils.drawRotatedString(getText(), g2, (float) labelX,
                (float) labelY, getTextAnchor(), getRotationAngle(),
                getRotationAnchor());
        if (isOutlineVisible()) {
            g2.setStroke(getOutlineStroke());
            g2.setPaint(getOutlinePaint());
            g2.draw(hotspot);
        }

        String toolTip = getToolTipText();
        String url = getURL();
        if (toolTip != null || url != null) {
            addEntity(info, hotspot, rendererIndex, toolTip, url);
        }

    }
```

### Metode B — `DeviationStepRenderer.drawPrimaryLineAsPath`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/DeviationStepRenderer.java:241-287` (`40` baris efektif)
- **Signature**: `protected void drawPrimaryLineAsPath(XYItemRendererState state, Graphics2D g2, XYPlot plot, XYDataset dataset, int pass, int series, int item, ValueAxis domainAxis, ValueAxis rangeAxis, Rectangle2D dataArea)`

```java
    protected void drawPrimaryLineAsPath(XYItemRendererState state,
                                         Graphics2D g2, XYPlot plot, XYDataset dataset, int pass,
                                         int series, int item, ValueAxis domainAxis, ValueAxis rangeAxis,
                                         Rectangle2D dataArea) {

        RectangleEdge xAxisLocation = plot.getDomainAxisEdge();
        RectangleEdge yAxisLocation = plot.getRangeAxisEdge();

        // get the data point...
        double x1 = dataset.getXValue(series, item);
        double y1 = dataset.getYValue(series, item);
        double transX1 = domainAxis.valueToJava2D(x1, dataArea, xAxisLocation);
        double transY1 = rangeAxis.valueToJava2D(y1, dataArea, yAxisLocation);

        XYLineAndShapeRenderer.State s = (XYLineAndShapeRenderer.State) state;
        // update path to reflect latest point
        if (!Double.isNaN(transX1) && !Double.isNaN(transY1)) {
            float x = (float) transX1;
            float y = (float) transY1;
            PlotOrientation orientation = plot.getOrientation();
            if (orientation == PlotOrientation.HORIZONTAL) {
                x = (float) transY1;
                y = (float) transX1;
            }
            if (s.isLastPointGood()) {
                if (item > 0) {
                    if (orientation == PlotOrientation.HORIZONTAL) {
                        s.seriesPath.lineTo(s.seriesPath.getCurrentPoint().getX(), y);
                    } else {
                        s.seriesPath.lineTo(x, s.seriesPath.getCurrentPoint().getY());
                    }
                }
                s.seriesPath.lineTo(x, y);
            }
            else {
                s.seriesPath.moveTo(x, y);
            }
            s.setLastPointGood(true);
        } else {
            s.setLastPointGood(false);
        }
        // if this is the last item, draw the path ...
        if (item == s.getLastItemIndex()) {
            // draw path
            drawFirstPassShape(g2, pass, series, item, s.seriesPath);
        }
    }
```

---

## Rank #57 — Stage-1 Pair #262 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.970145** (`prob_ab=0.956104`, `prob_ba=0.984185`) |
| `prob_diff` | `0.028081` |
| `semantic_sim` (Stage-1) | `0.6476` |
| `token_jaccard` (Type-2) | `0.4901` |
| `token_seq_ratio` (Type-2) | `0.4711` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `DefaultIntervalCategoryDataset.setCategoryKeys`
- **Lokasi**: `src/main/java/org/jfree/data/category/DefaultIntervalCategoryDataset.java:319-334` (`16` baris efektif)
- **Signature**: `public void setCategoryKeys(Comparable[] categoryKeys)`

```java
    public void setCategoryKeys(Comparable[] categoryKeys) {
        Args.nullNotPermitted(categoryKeys, "categoryKeys");
        if (categoryKeys.length != getCategoryCount()) {
            throw new IllegalArgumentException(
                    "The number of categories does not match the data.");
        }
        for (int i = 0; i < categoryKeys.length; i++) {
            if (categoryKeys[i] == null) {
                throw new IllegalArgumentException(
                    "DefaultIntervalCategoryDataset.setCategoryKeys(): "
                    + "null category not permitted.");
            }
        }
        this.categoryKeys = categoryKeys;
        fireDatasetChanged();
    }
```

### Metode B — `DefaultXYZDataset.addSeries`
- **Lokasi**: `src/main/java/org/jfree/data/xy/DefaultXYZDataset.java:295-317` (`23` baris efektif)
- **Signature**: `public void addSeries(S seriesKey, double[][] data)`

```java
    public void addSeries(S seriesKey, double[][] data) {
        Args.nullNotPermitted(seriesKey, "seriesKey");
        Args.nullNotPermitted(data, "data");
        if (data.length != 3) {
            throw new IllegalArgumentException(
                    "The 'data' array must have length == 3.");
        }
        if (data[0].length != data[1].length
                || data[0].length != data[2].length) {
            throw new IllegalArgumentException("The 'data' array must contain "
                    + "three arrays all having the same length.");
        }
        int seriesIndex = indexOf(seriesKey);
        if (seriesIndex == -1) {  // add a new series
            this.seriesKeys.add(seriesKey);
            this.seriesList.add(data);
        }
        else {  // replace an existing series
            this.seriesList.remove(seriesIndex);
            this.seriesList.add(seriesIndex, data);
        }
        notifyListeners(new DatasetChangeEvent(this, this));
    }
```

---

## Rank #58 — Stage-1 Pair #61 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.970125** (`prob_ab=0.987853`, `prob_ba=0.952397`) |
| `prob_diff` | `0.035455` |
| `semantic_sim` (Stage-1) | `0.7485` |
| `token_jaccard` (Type-2) | `0.3631` |
| `token_seq_ratio` (Type-2) | `0.2709` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `XYPointerAnnotation.draw`
- **Lokasi**: `src/main/java/org/jfree/chart/annotations/XYPointerAnnotation.java:361-438` (`67` baris efektif)
- **Signature**: `@Override public void draw(Graphics2D g2, XYPlot plot, Rectangle2D dataArea, ValueAxis domainAxis, ValueAxis rangeAxis, int rendererIndex, PlotRenderingInfo info)`

```java
    @Override
    public void draw(Graphics2D g2, XYPlot plot, Rectangle2D dataArea,
            ValueAxis domainAxis, ValueAxis rangeAxis, int rendererIndex, 
            PlotRenderingInfo info) {

        PlotOrientation orientation = plot.getOrientation();
        RectangleEdge domainEdge = Plot.resolveDomainAxisLocation(
                plot.getDomainAxisLocation(), orientation);
        RectangleEdge rangeEdge = Plot.resolveRangeAxisLocation(
                plot.getRangeAxisLocation(), orientation);
        double j2DX = domainAxis.valueToJava2D(getX(), dataArea, domainEdge);
        double j2DY = rangeAxis.valueToJava2D(getY(), dataArea, rangeEdge);
        if (orientation == PlotOrientation.HORIZONTAL) {
            double temp = j2DX;
            j2DX = j2DY;
            j2DY = temp;
        }
        double startX = j2DX + Math.cos(this.angle) * this.baseRadius;
        double startY = j2DY + Math.sin(this.angle) * this.baseRadius;

        double endX = j2DX + Math.cos(this.angle) * this.tipRadius;
        double endY = j2DY + Math.sin(this.angle) * this.tipRadius;

        double arrowBaseX = endX + Math.cos(this.angle) * this.arrowLength;
        double arrowBaseY = endY + Math.sin(this.angle) * this.arrowLength;

        double arrowLeftX = arrowBaseX
                + Math.cos(this.angle + Math.PI / 2.0) * this.arrowWidth;
        double arrowLeftY = arrowBaseY
                + Math.sin(this.angle + Math.PI / 2.0) * this.arrowWidth;

        double arrowRightX = arrowBaseX
                - Math.cos(this.angle + Math.PI / 2.0) * this.arrowWidth;
        double arrowRightY = arrowBaseY
                - Math.sin(this.angle + Math.PI / 2.0) * this.arrowWidth;

        GeneralPath arrow = new GeneralPath();
        arrow.moveTo((float) endX, (float) endY);
        arrow.lineTo((float) arrowLeftX, (float) arrowLeftY);
        arrow.lineTo((float) arrowRightX, (float) arrowRightY);
        arrow.closePath();

        g2.setStroke(this.arrowStroke);
        g2.setPaint(this.arrowPaint);
        Line2D line = new Line2D.Double(startX, startY, arrowBaseX, arrowBaseY);
        g2.draw(line);
        g2.fill(arrow);

        // draw the label
        double labelX = j2DX + Math.cos(this.angle) * (this.baseRadius
                + this.labelOffset);
        double labelY = j2DY + Math.sin(this.angle) * (this.baseRadius
                + this.labelOffset);
        g2.setFont(getFont());
        Shape hotspot = TextUtils.calculateRotatedStringBounds(
                getText(), g2, (float) labelX, (float) labelY, getTextAnchor(),
                getRotationAngle(), getRotationAnchor());
        if (getBackgroundPaint() != null) {
            g2.setPaint(getBackgroundPaint());
            g2.fill(hotspot);
        }
        g2.setPaint(getPaint());
        TextUtils.drawRotatedString(getText(), g2, (float) labelX,
                (float) labelY, getTextAnchor(), getRotationAngle(),
                getRotationAnchor());
        if (isOutlineVisible()) {
            g2.setStroke(getOutlineStroke());
            g2.setPaint(getOutlinePaint());
            g2.draw(hotspot);
        }

        String toolTip = getToolTipText();
        String url = getURL();
        if (toolTip != null || url != null) {
            addEntity(info, hotspot, rendererIndex, toolTip, url);
        }

    }
```

### Metode B — `XYDotRenderer.drawItem`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/XYDotRenderer.java:197-237` (`34` baris efektif)
- **Signature**: `@Override public void drawItem(Graphics2D g2, XYItemRendererState state, Rectangle2D dataArea, PlotRenderingInfo info, XYPlot plot, ValueAxis domainAxis, ValueAxis rangeAxis, XYDataset dataset, int series, int item, CrosshairState crosshairState, int pass)`

```java
    @Override
    public void drawItem(Graphics2D g2, XYItemRendererState state,
            Rectangle2D dataArea, PlotRenderingInfo info, XYPlot plot,
            ValueAxis domainAxis, ValueAxis rangeAxis, XYDataset dataset,
            int series, int item, CrosshairState crosshairState, int pass) {

        // do nothing if item is not visible
        if (!getItemVisible(series, item)) {
            return;
        }

        // get the data point...
        double x = dataset.getXValue(series, item);
        double y = dataset.getYValue(series, item);
        double adjx = (this.dotWidth - 1) / 2.0;
        double adjy = (this.dotHeight - 1) / 2.0;
        if (!Double.isNaN(y)) {
            RectangleEdge xAxisLocation = plot.getDomainAxisEdge();
            RectangleEdge yAxisLocation = plot.getRangeAxisEdge();
            double transX = domainAxis.valueToJava2D(x, dataArea,
                    xAxisLocation) - adjx;
            double transY = rangeAxis.valueToJava2D(y, dataArea, yAxisLocation)
                    - adjy;

            g2.setPaint(getItemPaint(series, item));
            PlotOrientation orientation = plot.getOrientation();
            if (orientation == PlotOrientation.HORIZONTAL) {
                g2.fillRect((int) transY, (int) transX, this.dotHeight,
                        this.dotWidth);
            }
            else if (orientation == PlotOrientation.VERTICAL) {
                g2.fillRect((int) transX, (int) transY, this.dotWidth,
                        this.dotHeight);
            }

            int datasetIndex = plot.indexOf(dataset);
            updateCrosshairValues(crosshairState, x, y, datasetIndex,
                    transX, transY, orientation);
        }

    }
```

---

## Rank #59 — Stage-1 Pair #333 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.969726** (`prob_ab=0.988949`, `prob_ba=0.950503`) |
| `prob_diff` | `0.038446` |
| `semantic_sim` (Stage-1) | `0.6256` |
| `token_jaccard` (Type-2) | `0.4444` |
| `token_seq_ratio` (Type-2) | `0.3362` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `CategoryPlot.handleClick`
- **Lokasi**: `src/main/java/org/jfree/chart/plot/CategoryPlot.java:2030-2050` (`18` baris efektif)
- **Signature**: `@Override public void handleClick(int x, int y, PlotRenderingInfo info)`

```java
    @Override
    public void handleClick(int x, int y, PlotRenderingInfo info) {

        Rectangle2D dataArea = info.getDataArea();
        if (dataArea.contains(x, y)) {
            // set the anchor value for the range axis...
            double java2D = 0.0;
            if (this.orientation == PlotOrientation.HORIZONTAL) {
                java2D = x;
            } else if (this.orientation == PlotOrientation.VERTICAL) {
                java2D = y;
            }
            RectangleEdge edge = Plot.resolveRangeAxisLocation(
                    getRangeAxisLocation(), this.orientation);
            double value = getRangeAxis().java2DToValue(
                    java2D, info.getDataArea(), edge);
            setAnchorValue(value);
            setRangeCrosshairValue(value);
        }

    }
```

### Metode B — `XYDotRenderer.drawItem`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/XYDotRenderer.java:197-237` (`34` baris efektif)
- **Signature**: `@Override public void drawItem(Graphics2D g2, XYItemRendererState state, Rectangle2D dataArea, PlotRenderingInfo info, XYPlot plot, ValueAxis domainAxis, ValueAxis rangeAxis, XYDataset dataset, int series, int item, CrosshairState crosshairState, int pass)`

```java
    @Override
    public void drawItem(Graphics2D g2, XYItemRendererState state,
            Rectangle2D dataArea, PlotRenderingInfo info, XYPlot plot,
            ValueAxis domainAxis, ValueAxis rangeAxis, XYDataset dataset,
            int series, int item, CrosshairState crosshairState, int pass) {

        // do nothing if item is not visible
        if (!getItemVisible(series, item)) {
            return;
        }

        // get the data point...
        double x = dataset.getXValue(series, item);
        double y = dataset.getYValue(series, item);
        double adjx = (this.dotWidth - 1) / 2.0;
        double adjy = (this.dotHeight - 1) / 2.0;
        if (!Double.isNaN(y)) {
            RectangleEdge xAxisLocation = plot.getDomainAxisEdge();
            RectangleEdge yAxisLocation = plot.getRangeAxisEdge();
            double transX = domainAxis.valueToJava2D(x, dataArea,
                    xAxisLocation) - adjx;
            double transY = rangeAxis.valueToJava2D(y, dataArea, yAxisLocation)
                    - adjy;

            g2.setPaint(getItemPaint(series, item));
            PlotOrientation orientation = plot.getOrientation();
            if (orientation == PlotOrientation.HORIZONTAL) {
                g2.fillRect((int) transY, (int) transX, this.dotHeight,
                        this.dotWidth);
            }
            else if (orientation == PlotOrientation.VERTICAL) {
                g2.fillRect((int) transX, (int) transY, this.dotWidth,
                        this.dotHeight);
            }

            int datasetIndex = plot.indexOf(dataset);
            updateCrosshairValues(crosshairState, x, y, datasetIndex,
                    transX, transY, orientation);
        }

    }
```

---

## Rank #60 — Stage-1 Pair #313 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.968994** (`prob_ab=0.941331`, `prob_ba=0.996656`) |
| `prob_diff` | `0.055325` |
| `semantic_sim` (Stage-1) | `0.6306` |
| `token_jaccard` (Type-2) | `0.4696` |
| `token_seq_ratio` (Type-2) | `0.3787` |
| `scope` | `same_package` |
| `return_type` | `void` |

### Metode A — `TimeSeries.updateBoundsForRemovedItem`
- **Lokasi**: `src/main/java/org/jfree/data/time/TimeSeries.java:1180-1190` (`11` baris efektif)
- **Signature**: `private void updateBoundsForRemovedItem(TimeSeriesDataItem item)`

```java
    private void updateBoundsForRemovedItem(TimeSeriesDataItem item) {
        Number yN = item.getValue();
        if (yN != null) {
            double y = yN.doubleValue();
            if (!Double.isNaN(y)) {
                if (y <= this.minY || y >= this.maxY) {
                    updateMinMaxYByIteration();
                }
            }
        }
    }
```

### Metode B — `TimeSeriesTableModel.setValueAt`
- **Lokasi**: `src/main/java/org/jfree/data/time/TimeSeriesTableModel.java:228-254` (`22` baris efektif)
- **Signature**: `@Override public void setValueAt(Object value, int row, int column)`

```java
    @Override
    public void setValueAt(Object value, int row, int column) {

        if (row < this.series.getItemCount()) {

            // update the time series appropriately
            if (column == 1) {
                try {
                    Double v = Double.valueOf(value.toString());
                    this.series.update(row, v);

                }
                catch (NumberFormatException nfe) {
                    System.err.println("Number format exception");
                }
            }
        }
        else {
            if (column == 0) {
                // this.series.getClass().valueOf(value.toString());
                this.newTimePeriod = null;
            }
            else if (column == 1) {
                this.newValue = Double.valueOf(value.toString());
            }
        }
    }
```

---

## Rank #61 — Stage-1 Pair #243 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.967260** (`prob_ab=0.953535`, `prob_ba=0.980986`) |
| `prob_diff` | `0.027450` |
| `semantic_sim` (Stage-1) | `0.6535` |
| `token_jaccard` (Type-2) | `0.4903` |
| `token_seq_ratio` (Type-2) | `0.3486` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `SymbolAxis.autoAdjustRange`
- **Lokasi**: `src/main/java/org/jfree/chart/axis/SymbolAxis.java:401-461` (`53` baris efektif)
- **Signature**: `@Override protected void autoAdjustRange()`

```java
    @Override
    protected void autoAdjustRange() {
        Plot plot = getPlot();
        if (plot == null) {
            return;  // no plot, no data
        }

        if (plot instanceof ValueAxisPlot) {

            // ensure that all the symbols are displayed
            double upper = this.symbols.size() - 1;
            double lower = 0;
            double range = upper - lower;

            // ensure the autorange is at least <minRange> in size...
            double minRange = getAutoRangeMinimumSize();
            if (range < minRange) {
                upper = (upper + lower + minRange) / 2;
                lower = (upper + lower - minRange) / 2;
            }

            // this ensure that the grid bands will be displayed correctly.
            double upperMargin = 0.5;
            double lowerMargin = 0.5;

            if (getAutoRangeIncludesZero()) {
                if (getAutoRangeStickyZero()) {
                    if (upper <= 0.0) {
                        upper = 0.0;
                    } else {
                        upper = upper + upperMargin;
                    }
                    if (lower >= 0.0) {
                        lower = 0.0;
                    } else {
                        lower = lower - lowerMargin;
                    }
                } else {
                    upper = Math.max(0.0, upper + upperMargin);
                    lower = Math.min(0.0, lower - lowerMargin);
                }
            } else {
                if (getAutoRangeStickyZero()) {
                    if (upper <= 0.0) {
                        upper = Math.min(0.0, upper + upperMargin);
                    } else {
                        upper = upper + upperMargin * range;
                    }
                    if (lower >= 0.0) {
                        lower = Math.max(0.0, lower - lowerMargin);
                    } else {
                        lower = lower - lowerMargin;
                    }
                } else {
                    upper = upper + upperMargin;
                    lower = lower - lowerMargin;
                }
            }
            setRange(new Range(lower, upper), false, false);
        }
    }
```

### Metode B — `XYSeries.updateBoundsForRemovedItem`
- **Lokasi**: `src/main/java/org/jfree/data/xy/XYSeries.java:231-260` (`30` baris efektif)
- **Signature**: `private void updateBoundsForRemovedItem(XYDataItem item)`

```java
    private void updateBoundsForRemovedItem(XYDataItem item) {
        boolean itemContributesToXBounds = false;
        boolean itemContributesToYBounds = false;
        double x = item.getXValue();
        if (!Double.isNaN(x)) {
            if (x <= this.minX || x >= this.maxX) {
                itemContributesToXBounds = true;
            }
        }
        if (item.getY() != null) {
            double y = item.getYValue();
            if (!Double.isNaN(y)) {
                if (y <= this.minY || y >= this.maxY) {
                    itemContributesToYBounds = true;
                }
            }
        }
        if (itemContributesToYBounds) {
            findBoundsByIteration();
        }
        else if (itemContributesToXBounds) {
            if (getAutoSort()) {
                this.minX = getX(0).doubleValue();
                this.maxX = getX(getItemCount() - 1).doubleValue();
            }
            else {
                findBoundsByIteration();
            }
        }
    }
```

---

## Rank #62 — Stage-1 Pair #191 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.967018** (`prob_ab=0.957952`, `prob_ba=0.976084`) |
| `prob_diff` | `0.018132` |
| `semantic_sim` (Stage-1) | `0.6716` |
| `token_jaccard` (Type-2) | `0.4279` |
| `token_seq_ratio` (Type-2) | `0.4235` |
| `scope` | `cross_package` |
| `return_type` | `double` |

### Metode A — `Statistics.calculateMedian`
- **Lokasi**: `src/main/java/org/jfree/data/statistics/Statistics.java:235-266` (`31` baris efektif)
- **Signature**: `public static double calculateMedian(List<? extends Number> values, int start, int end, boolean copyAndSort)`

```java
    public static double calculateMedian(List<? extends Number> values,
                                         int start, int end, boolean copyAndSort) {

        double result = Double.NaN;
        if (copyAndSort) {
            List working = new ArrayList(end - start + 1);
            for (int i = start; i <= end; i++) {
                working.add(values.get(i));
            }
            Collections.sort(working);
            result = calculateMedian(working, false);
        }
        else {
            int count = end - start + 1;
            if (count > 0) {
                if (count % 2 == 1) {
                    if (count > 1) {
                        Number value = values.get(start + (count - 1) / 2);
                        result = value.doubleValue();
                    } else {
                        Number value = values.get(start);
                        result = value.doubleValue();
                    }
                } else {
                    Number value1 = values.get(start + count / 2 - 1);
                    Number value2 = values.get(start + count / 2);
                    result = (value1.doubleValue() + value2.doubleValue()) / 2.0;
                }
            }
        }
        return result;
    }
```

### Metode B — `XYSeriesCollection.getRangeUpperBound`
- **Lokasi**: `src/main/java/org/jfree/data/xy/XYSeriesCollection.java:680-697` (`18` baris efektif)
- **Signature**: `@Override public double getRangeUpperBound(boolean includeInterval)`

```java
    @Override
    public double getRangeUpperBound(boolean includeInterval) {
        double result = Double.NaN;
        int seriesCount = getSeriesCount();
        for (int s = 0; s < seriesCount; s++) {
            XYSeries<S> series = getSeries(s);
            double hiY = series.getMaxY();
            if (Double.isNaN(result)) {
                result = hiY;
            }
            else {
                if (!Double.isNaN(hiY)) {
                    result = Math.max(result, hiY);
                }
            }
        }
        return result;
    }
```

---

## Rank #63 — Stage-1 Pair #93 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.966974** (`prob_ab=0.939471`, `prob_ba=0.994477`) |
| `prob_diff` | `0.055007` |
| `semantic_sim` (Stage-1) | `0.7290` |
| `token_jaccard` (Type-2) | `0.3854` |
| `token_seq_ratio` (Type-2) | `0.4145` |
| `scope` | `cross_package` |
| `return_type` | `Range` |

### Metode A — `DatasetUtils.iterateRangeBounds`
- **Lokasi**: `src/main/java/org/jfree/data/general/DatasetUtils.java:907-965` (`56` baris efektif)
- **Signature**: `public static <R extends Comparable<R>, C extends Comparable<C>> Range iterateRangeBounds(CategoryDataset<R, C> dataset, boolean includeInterval)`

```java
    public static <R extends Comparable<R>, C extends Comparable<C>> Range 
            iterateRangeBounds(CategoryDataset<R, C> dataset,
            boolean includeInterval) {
        double minimum = Double.POSITIVE_INFINITY;
        double maximum = Double.NEGATIVE_INFINITY;
        int rowCount = dataset.getRowCount();
        int columnCount = dataset.getColumnCount();
        if (includeInterval && dataset instanceof IntervalCategoryDataset) {
            // handle the special case where the dataset has y-intervals that
            // we want to measure
            @SuppressWarnings("unchecked")
            IntervalCategoryDataset<R, C> icd = (IntervalCategoryDataset) dataset;
            Number value, lvalue, uvalue;
            for (int row = 0; row < rowCount; row++) {
                for (int column = 0; column < columnCount; column++) {
                    value = icd.getValue(row, column);
                    double v;
                    if ((value != null)
                            && !Double.isNaN(v = value.doubleValue())) {
                        minimum = Math.min(v, minimum);
                        maximum = Math.max(v, maximum);
                    }
                    lvalue = icd.getStartValue(row, column);
                    if (lvalue != null
                            && !Double.isNaN(v = lvalue.doubleValue())) {
                        minimum = Math.min(v, minimum);
                        maximum = Math.max(v, maximum);
                    }
                    uvalue = icd.getEndValue(row, column);
                    if (uvalue != null
                            && !Double.isNaN(v = uvalue.doubleValue())) {
                        minimum = Math.min(v, minimum);
                        maximum = Math.max(v, maximum);
                    }
                }
            }
        }
        else {
            // handle the standard case (plain CategoryDataset)
            for (int row = 0; row < rowCount; row++) {
                for (int column = 0; column < columnCount; column++) {
                    Number value = dataset.getValue(row, column);
                    if (value != null) {
                        double v = value.doubleValue();
                        if (!Double.isNaN(v)) {
                            minimum = Math.min(minimum, v);
                            maximum = Math.max(maximum, v);
                        }
                    }
                }
            }
        }
        if (minimum == Double.POSITIVE_INFINITY) {
            return null;
        }
        else {
            return new Range(minimum, maximum);
        }
    }
```

### Metode B — `XYSeriesCollection.getDomainBounds`
- **Lokasi**: `src/main/java/org/jfree/data/xy/XYSeriesCollection.java:519-546` (`28` baris efektif)
- **Signature**: `@Override public Range getDomainBounds(boolean includeInterval)`

```java
    @Override
    public Range getDomainBounds(boolean includeInterval) {
        if (includeInterval) {
            return this.intervalDelegate.getDomainBounds(true);
        }
        else {
            double lower = Double.POSITIVE_INFINITY;
            double upper = Double.NEGATIVE_INFINITY;
            int seriesCount = getSeriesCount();
            for (int s = 0; s < seriesCount; s++) {
                XYSeries<S> series = getSeries(s);
                double minX = series.getMinX();
                if (!Double.isNaN(minX)) {
                    lower = Math.min(lower, minX);
                }
                double maxX = series.getMaxX();
                if (!Double.isNaN(maxX)) {
                    upper = Math.max(upper, maxX);
                }
            }
            if (lower > upper) {
                return null;
            }
            else {
                return new Range(lower, upper);
            }
        }
    }
```

---

## Rank #64 — Stage-1 Pair #389 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.963791** (`prob_ab=0.979235`, `prob_ba=0.948346`) |
| `prob_diff` | `0.030889` |
| `semantic_sim` (Stage-1) | `0.6061` |
| `token_jaccard` (Type-2) | `0.4907` |
| `token_seq_ratio` (Type-2) | `0.4083` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `ChartPanel.doSaveAs`
- **Lokasi**: `src/main/java/org/jfree/chart/swing/ChartPanel.java:2461-2485` (`24` baris efektif)
- **Signature**: `public void doSaveAs(int w, int h) throws IOException`

```java
    public void doSaveAs(int w, int h) throws IOException {
        JFileChooser fileChooser = new JFileChooser();
        fileChooser.setCurrentDirectory(this.defaultDirectoryForSaveAs);
        FileNameExtensionFilter filter = new FileNameExtensionFilter(
                    localizationResources.getString("PNG_Image_Files"), "png");
        fileChooser.addChoosableFileFilter(filter);
        fileChooser.setFileFilter(filter);

        int option = fileChooser.showSaveDialog(this);
        if (option == JFileChooser.APPROVE_OPTION) {
            String filename = fileChooser.getSelectedFile().getPath();
            if (isEnforceFileExtensions()) {
                if (!filename.endsWith(".png")) {
                    filename = filename + ".png";
                }
            }
            if (w <= 0) {
            	w = getWidth();
            }
            if (h <= 0) {
            	h = getHeight();
            }
            ChartUtils.saveChartAsPNG(new File(filename), this.chart, w, h);
        }
    }
```

### Metode B — `DefaultAxisEditor.attemptTickLabelFontSelection`
- **Lokasi**: `src/main/java/org/jfree/chart/swing/editor/DefaultAxisEditor.java:440-455` (`13` baris efektif)
- **Signature**: `public void attemptTickLabelFontSelection()`

```java
    public void attemptTickLabelFontSelection() {

        FontChooserPanel panel = new FontChooserPanel(this.tickLabelFont);
        int result = JOptionPane.showConfirmDialog(this, panel,
            localizationResources.getString("Font_Selection"),
            JOptionPane.OK_CANCEL_OPTION, JOptionPane.PLAIN_MESSAGE);

        if (result == JOptionPane.OK_OPTION) {
            this.tickLabelFont = panel.getSelectedFont();
            this.tickLabelFontField.setText(
                this.tickLabelFont.getFontName() + " "
                + this.tickLabelFont.getSize()
            );
        }

    }
```

---

## Rank #65 — Stage-1 Pair #3 (`same_class`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.960286** (`prob_ab=0.963575`, `prob_ba=0.956997`) |
| `prob_diff` | `0.006577` |
| `semantic_sim` (Stage-1) | `0.9241` |
| `token_jaccard` (Type-2) | `0.3842` |
| `token_seq_ratio` (Type-2) | `0.3592` |
| `scope` | `same_class` |
| `return_type` | `Point2D[]` |

### Metode A — `XYBezierRenderer.getFinalPoints`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/XYBezierRenderer.java:500-508` (`8` baris efektif)
- **Signature**: `private Point2D[] getFinalPoints(XYBezierState s)`

```java
	private Point2D[] getFinalPoints(XYBezierState s) {
		Point2D[] final3Points = new Point2D[4];
		final3Points[1] = s.points.get(0);
		final3Points[2] = s.points.get(1);
		final3Points[3] = s.points.get(2); 
		// No need for final3Points[0]. Not required
		Point2D[] pFinal = calcSegmentPointsFinal(final3Points);//TENSION = 1.5
		return pFinal;
	}
```

### Metode B — `XYBezierRenderer.calculateSegmentPoints`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/XYBezierRenderer.java:519-533` (`14` baris efektif)
- **Signature**: `private Point2D[] calculateSegmentPoints(Point2D[] original4Points)`

```java
	private Point2D[] calculateSegmentPoints(Point2D[] original4Points) {
		Point2D[] points = new Point2D[4];
		points[0] = original4Points[1];
		points[3] = original4Points[2];
		for(int i = 1; i < 3; i++) {
			Point2D aux1 = calcUnitaryVector(original4Points[i-1], original4Points[i]);
			Point2D aux2 = calcUnitaryVector(original4Points[i+1], original4Points[i]);
			Point2D aux3 = calcUnitaryVector(aux2, aux1);
			
			double x = original4Points[i].getX() + Math.pow(-1.0, i+1) * tension * aux3.getX();
			double y = original4Points[i].getY() + Math.pow(-1.0, i+1) * tension * aux3.getY();
			points[i] = new Point2D.Double(x, y);
		}
		return points;
	}
```

---

## Rank #66 — Stage-1 Pair #261 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.959666** (`prob_ab=0.936807`, `prob_ba=0.982524`) |
| `prob_diff` | `0.045717` |
| `semantic_sim` (Stage-1) | `0.6479` |
| `token_jaccard` (Type-2) | `0.4526` |
| `token_seq_ratio` (Type-2) | `0.3027` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `CategoryTextAnnotation.draw`
- **Lokasi**: `src/main/java/org/jfree/chart/annotations/CategoryTextAnnotation.java:174-209` (`32` baris efektif)
- **Signature**: `@Override public void draw(Graphics2D g2, CategoryPlot plot, Rectangle2D dataArea, CategoryAxis domainAxis, ValueAxis rangeAxis)`

```java
    @Override
    public void draw(Graphics2D g2, CategoryPlot plot, Rectangle2D dataArea,
            CategoryAxis domainAxis, ValueAxis rangeAxis) {

        CategoryDataset dataset = plot.getDataset();
        int catIndex = dataset.getColumnIndex(this.category);
        int catCount = dataset.getColumnCount();

        float anchorX = 0.0f;
        float anchorY = 0.0f;
        PlotOrientation orientation = plot.getOrientation();
        RectangleEdge domainEdge = Plot.resolveDomainAxisLocation(
                plot.getDomainAxisLocation(), orientation);
        RectangleEdge rangeEdge = Plot.resolveRangeAxisLocation(
                plot.getRangeAxisLocation(), orientation);

        if (orientation == PlotOrientation.HORIZONTAL) {
            anchorY = (float) domainAxis.getCategoryJava2DCoordinate(
                    this.categoryAnchor, catIndex, catCount, dataArea,
                    domainEdge);
            anchorX = (float) rangeAxis.valueToJava2D(this.value, dataArea,
                    rangeEdge);
        }
        else if (orientation == PlotOrientation.VERTICAL) {
            anchorX = (float) domainAxis.getCategoryJava2DCoordinate(
                    this.categoryAnchor, catIndex, catCount, dataArea,
                    domainEdge);
            anchorY = (float) rangeAxis.valueToJava2D(this.value, dataArea,
                    rangeEdge);
        }
        g2.setFont(getFont());
        g2.setPaint(getPaint());
        TextUtils.drawRotatedString(getText(), g2, anchorX, anchorY,
                getTextAnchor(), getRotationAngle(), getRotationAnchor());

    }
```

### Metode B — `CategoryPlot.handleClick`
- **Lokasi**: `src/main/java/org/jfree/chart/plot/CategoryPlot.java:2030-2050` (`18` baris efektif)
- **Signature**: `@Override public void handleClick(int x, int y, PlotRenderingInfo info)`

```java
    @Override
    public void handleClick(int x, int y, PlotRenderingInfo info) {

        Rectangle2D dataArea = info.getDataArea();
        if (dataArea.contains(x, y)) {
            // set the anchor value for the range axis...
            double java2D = 0.0;
            if (this.orientation == PlotOrientation.HORIZONTAL) {
                java2D = x;
            } else if (this.orientation == PlotOrientation.VERTICAL) {
                java2D = y;
            }
            RectangleEdge edge = Plot.resolveRangeAxisLocation(
                    getRangeAxisLocation(), this.orientation);
            double value = getRangeAxis().java2DToValue(
                    java2D, info.getDataArea(), edge);
            setAnchorValue(value);
            setRangeCrosshairValue(value);
        }

    }
```

---

## Rank #67 — Stage-1 Pair #106 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.958806** (`prob_ab=0.974264`, `prob_ba=0.943348`) |
| `prob_diff` | `0.030916` |
| `semantic_sim` (Stage-1) | `0.7156` |
| `token_jaccard` (Type-2) | `0.4633` |
| `token_seq_ratio` (Type-2) | `0.3730` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `RectangleAlignment.align`
- **Lokasi**: `src/main/java/org/jfree/chart/api/RectangleAlignment.java:81-144` (`63` baris efektif)
- **Signature**: `public void align(Rectangle2D rect, Rectangle2D frame)`

```java
    public void align(Rectangle2D rect, Rectangle2D frame) {
        Args.nullNotPermitted(rect, "rect");
        Args.nullNotPermitted(frame, "frame");
        double x = rect.getX();
        double y = rect.getY();
        double w = rect.getWidth();
        double h = rect.getHeight();

        switch (this) {
            case BOTTOM_CENTER:
                x = frame.getCenterX() - rect.getWidth() / 2.0;
                y = frame.getMaxY() - h;
                break;
            case BOTTOM_LEFT:
                x = frame.getX();
                y = frame.getMaxY() - h;
                break;
            case BOTTOM_RIGHT:
                x = frame.getMaxX() - w;
                y = frame.getMaxY() - h;
                break;
            case CENTER:
                x = frame.getCenterX() - rect.getWidth() / 2.0;
                y = frame.getCenterY() - rect.getHeight() / 2.0;
                break;
            case FILL:
                x = frame.getX();
                y = frame.getY();
                w = frame.getWidth();
                h = frame.getHeight();
                break;
            case FILL_HORIZONTAL:
                x = frame.getX();
                w = frame.getWidth();
                break;
            case FILL_VERTICAL:
                y = frame.getY();
                h = frame.getHeight();
                break;
            case CENTER_LEFT:
                x = frame.getX(); 
                y = frame.getCenterY() - rect.getHeight() / 2.0;
                break;
            case CENTER_RIGHT:
                x = frame.getMaxX() - w;                
                y = frame.getCenterY() - rect.getHeight() / 2.0;
                break;
            case TOP_CENTER:
                x = frame.getCenterX() - rect.getWidth() / 2.0;
                y = frame.getY();                
                break;
            case TOP_LEFT:
                x = frame.getX();
                y = frame.getY();                
                break;
            case TOP_RIGHT:
                x = frame.getMaxX() - w; 
                y = frame.getY();                
                break;
            default:
                throw new IllegalStateException("Unexpected RectangleAlignment value");
        }
        rect.setRect(x, y, w, h);
    }
```

### Metode B — `Axis.createAndAddEntity`
- **Lokasi**: `src/main/java/org/jfree/chart/axis/Axis.java:1072-1107` (`35` baris efektif)
- **Signature**: `protected void createAndAddEntity(double cursor, AxisState state, Rectangle2D dataArea, RectangleEdge edge, PlotRenderingInfo plotState)`

```java
    protected void createAndAddEntity(double cursor, AxisState state,
            Rectangle2D dataArea, RectangleEdge edge,
            PlotRenderingInfo plotState) {

        Args.nullNotPermitted(edge, "edge");
        if (plotState == null || plotState.getOwner() == null) {
            return;  // no need to create entity if we can't save it anyways...
        }
        Rectangle2D hotspot = null;
        switch (edge) {
            case TOP:
                hotspot = new Rectangle2D.Double(dataArea.getX(),
                        state.getCursor(), dataArea.getWidth(),
                        cursor - state.getCursor());
                break;
            case BOTTOM:
                hotspot = new Rectangle2D.Double(dataArea.getX(), cursor,
                        dataArea.getWidth(), state.getCursor() - cursor);
                break;
            case LEFT:
                hotspot = new Rectangle2D.Double(state.getCursor(),
                        dataArea.getY(), cursor - state.getCursor(),
                        dataArea.getHeight());
                break;
            case RIGHT:
                hotspot = new Rectangle2D.Double(cursor, dataArea.getY(),
                        state.getCursor() - cursor, dataArea.getHeight());
                break;
            default:
                break;
        }
        EntityCollection e = plotState.getOwner().getEntityCollection();
        if (e != null) {
            e.add(new AxisEntity(hotspot, this));
        }
    }
```

---

## Rank #68 — Stage-1 Pair #98 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.956873** (`prob_ab=0.925365`, `prob_ba=0.988380`) |
| `prob_diff` | `0.063015` |
| `semantic_sim` (Stage-1) | `0.7243` |
| `token_jaccard` (Type-2) | `0.4138` |
| `token_seq_ratio` (Type-2) | `0.4878` |
| `scope` | `cross_package` |
| `return_type` | `int` |

### Metode A — `SerialDate.lastDayOfMonth`
- **Lokasi**: `src/main/java/org/jfree/chart/date/SerialDate.java:508-521` (`12` baris efektif)
- **Signature**: `public static int lastDayOfMonth(int month, int yyyy)`

```java
    public static int lastDayOfMonth(int month, int yyyy) {

        final int result = LAST_DAY_OF_MONTH[month];
        if (month != FEBRUARY) {
            return result;
        }
        else if (isLeapYear(yyyy)) {
            return result + 1;
        }
        else {
            return result;
        }

    }
```

### Metode B — `Week.compareTo`
- **Lokasi**: `src/main/java/org/jfree/data/time/Week.java:495-526` (`18` baris efektif)
- **Signature**: `@Override public int compareTo(TimePeriod o1)`

```java
    @Override
    public int compareTo(TimePeriod o1) {

        int result;

        // CASE 1 : Comparing to another Week object
        // --------------------------------------------
        if (o1 instanceof Week) {
            Week w = (Week) o1;
            result = this.year - w.getYear().getYear();
            if (result == 0) {
                result = this.week - w.getWeek();
            }
        }

        // CASE 2 : Comparing to another TimePeriod object
        // -----------------------------------------------
        else if (o1 instanceof RegularTimePeriod) {
            // more difficult case - evaluate later...
            result = 0;
        }

        // CASE 3 : Comparing to a non-TimePeriod object
        // ---------------------------------------------
        else {
            // consider time periods to be ordered after general objects
            result = 1;
        }

        return result;

    }
```

---

## Rank #69 — Stage-1 Pair #178 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.955804** (`prob_ab=0.941708`, `prob_ba=0.969900`) |
| `prob_diff` | `0.028192` |
| `semantic_sim` (Stage-1) | `0.6760` |
| `token_jaccard` (Type-2) | `0.4279` |
| `token_seq_ratio` (Type-2) | `0.4235` |
| `scope` | `cross_package` |
| `return_type` | `double` |

### Metode A — `Statistics.calculateMedian`
- **Lokasi**: `src/main/java/org/jfree/data/statistics/Statistics.java:235-266` (`31` baris efektif)
- **Signature**: `public static double calculateMedian(List<? extends Number> values, int start, int end, boolean copyAndSort)`

```java
    public static double calculateMedian(List<? extends Number> values,
                                         int start, int end, boolean copyAndSort) {

        double result = Double.NaN;
        if (copyAndSort) {
            List working = new ArrayList(end - start + 1);
            for (int i = start; i <= end; i++) {
                working.add(values.get(i));
            }
            Collections.sort(working);
            result = calculateMedian(working, false);
        }
        else {
            int count = end - start + 1;
            if (count > 0) {
                if (count % 2 == 1) {
                    if (count > 1) {
                        Number value = values.get(start + (count - 1) / 2);
                        result = value.doubleValue();
                    } else {
                        Number value = values.get(start);
                        result = value.doubleValue();
                    }
                } else {
                    Number value1 = values.get(start + count / 2 - 1);
                    Number value2 = values.get(start + count / 2);
                    result = (value1.doubleValue() + value2.doubleValue()) / 2.0;
                }
            }
        }
        return result;
    }
```

### Metode B — `XYSeriesCollection.getRangeLowerBound`
- **Lokasi**: `src/main/java/org/jfree/data/xy/XYSeriesCollection.java:653-670` (`18` baris efektif)
- **Signature**: `@Override public double getRangeLowerBound(boolean includeInterval)`

```java
    @Override
    public double getRangeLowerBound(boolean includeInterval) {
        double result = Double.NaN;
        int seriesCount = getSeriesCount();
        for (int s = 0; s < seriesCount; s++) {
            XYSeries<S> series = getSeries(s);
            double lowY = series.getMinY();
            if (Double.isNaN(result)) {
                result = lowY;
            }
            else {
                if (!Double.isNaN(lowY)) {
                    result = Math.min(result, lowY);
                }
            }
        }
        return result;
    }
```

---

## Rank #70 — Stage-1 Pair #358 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.954980** (`prob_ab=0.971047`, `prob_ba=0.938913`) |
| `prob_diff` | `0.032134` |
| `semantic_sim` (Stage-1) | `0.6161` |
| `token_jaccard` (Type-2) | `0.4769` |
| `token_seq_ratio` (Type-2) | `0.3542` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `MeterNeedle.defaultDisplay`
- **Lokasi**: `src/main/java/org/jfree/chart/plot/compass/MeterNeedle.java:291-302` (`11` baris efektif)
- **Signature**: `protected void defaultDisplay(Graphics2D g2, Shape shape)`

```java
    protected void defaultDisplay(Graphics2D g2, Shape shape) {
        if (this.fillPaint != null) {
            g2.setPaint(this.fillPaint);
            g2.fill(shape);
        }

        if (this.outlinePaint != null) {
            g2.setStroke(this.outlineStroke);
            g2.setPaint(this.outlinePaint);
            g2.draw(shape);
        }
    }
```

### Metode B — `XYLineAndShapeRenderer.drawFirstPassShape`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/XYLineAndShapeRenderer.java:839-844` (`6` baris efektif)
- **Signature**: `protected void drawFirstPassShape(Graphics2D g2, int pass, int series, int item, Shape shape)`

```java
    protected void drawFirstPassShape(Graphics2D g2, int pass, int series,
                                      int item, Shape shape) {
        g2.setStroke(getItemStroke(series, item));
        g2.setPaint(getItemPaint(series, item));
        g2.draw(shape);
    }
```

---

## Rank #71 — Stage-1 Pair #9 (`cross_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.953122** (`prob_ab=0.952838`, `prob_ba=0.953405`) |
| `prob_diff` | `0.000567` |
| `semantic_sim` (Stage-1) | `0.8203` |
| `token_jaccard` (Type-2) | `0.4200` |
| `token_seq_ratio` (Type-2) | `0.4052` |
| `scope` | `cross_package` |
| `return_type` | `void` |

### Metode A — `DialValueIndicator.draw`
- **Lokasi**: `src/main/java/org/jfree/chart/plot/dial/DialValueIndicator.java:550-612` (`42` baris efektif)
- **Signature**: `@Override public void draw(Graphics2D g2, DialPlot plot, Rectangle2D frame, Rectangle2D view)`

```java
    @Override
    public void draw(Graphics2D g2, DialPlot plot, Rectangle2D frame,
            Rectangle2D view) {

        // work out the anchor point
        Rectangle2D f = DialPlot.rectangleByRadius(frame, this.radius,
                this.radius);
        Arc2D arc = new Arc2D.Double(f, this.angle, 0.0, Arc2D.OPEN);
        Point2D pt = arc.getStartPoint();

        // the indicator bounds is calculated from the templateValue (which
        // determines the minimum size), the maxTemplateValue (which, if
        // specified, provides a maximum size) and the actual value
        FontMetrics fm = g2.getFontMetrics(this.font);
        double value = plot.getValue(this.datasetIndex);
        String valueStr = this.formatter.format(value);
        Rectangle2D valueBounds = TextUtils.getTextBounds(valueStr, g2, fm);

        // calculate the bounds of the template value
        String s = this.formatter.format(this.templateValue);
        Rectangle2D tb = TextUtils.getTextBounds(s, g2, fm);
        double minW = tb.getWidth();
        double minH = tb.getHeight();

        double maxW = Double.MAX_VALUE;
        double maxH = Double.MAX_VALUE;
        if (this.maxTemplateValue != null) {
            s = this.formatter.format(this.maxTemplateValue);
            tb = TextUtils.getTextBounds(s, g2, fm);
            maxW = Math.max(tb.getWidth(), minW);
            maxH = Math.max(tb.getHeight(), minH);
        }
        double w = fixToRange(valueBounds.getWidth(), minW, maxW);
        double h = fixToRange(valueBounds.getHeight(), minH, maxH);

        // align this rectangle to the frameAnchor
        Rectangle2D bounds = RectangleAnchor.createRectangle(new Size2D(w, h),
                pt.getX(), pt.getY(), this.frameAnchor);

        // add the insets
        Rectangle2D fb = this.insets.createOutsetRectangle(bounds);

        // draw the background
        g2.setPaint(this.backgroundPaint);
        g2.fill(fb);

        // draw the border
        g2.setStroke(this.outlineStroke);
        g2.setPaint(this.outlinePaint);
        g2.draw(fb);

        // now find the text anchor point
        Shape savedClip = g2.getClip();
        g2.clip(fb);

        Point2D pt2 = this.valueAnchor.getAnchorPoint(bounds);
        g2.setPaint(this.paint);
        g2.setFont(this.font);
        TextUtils.drawAlignedString(valueStr, g2, (float) pt2.getX(),
                (float) pt2.getY(), this.textAnchor);
        g2.setClip(savedClip);

    }
```

### Metode B — `SpiderWebPlot.drawLabel`
- **Lokasi**: `src/main/java/org/jfree/chart/plot/SpiderWebPlot.java:1229-1257` (`22` baris efektif)
- **Signature**: `protected void drawLabel(Graphics2D g2, Rectangle2D plotArea, double value, int cat, double startAngle, double extent)`

```java
    protected void drawLabel(Graphics2D g2, Rectangle2D plotArea, double value,
                             int cat, double startAngle, double extent) {
        FontRenderContext frc = g2.getFontRenderContext();

        String label;
        if (this.dataExtractOrder == TableOrder.BY_ROW) {
            // if series are in rows, then the categories are the column keys
            label = this.labelGenerator.generateColumnLabel(this.dataset, cat);
        } else {
            // if series are in columns, then the categories are the row keys
            label = this.labelGenerator.generateRowLabel(this.dataset, cat);
        }

        Rectangle2D labelBounds = getLabelFont().getStringBounds(label, frc);
        LineMetrics lm = getLabelFont().getLineMetrics(label, frc);
        double ascent = lm.getAscent();

        Point2D labelLocation = calculateLabelLocation(labelBounds, ascent,
                plotArea, startAngle);

        Composite saveComposite = g2.getComposite();

        g2.setComposite(AlphaComposite.getInstance(AlphaComposite.SRC_OVER, 1.0f));
        g2.setPaint(getLabelPaint());
        g2.setFont(getLabelFont());
        g2.drawString(label, (float) labelLocation.getX(),
                (float) labelLocation.getY());
        g2.setComposite(saveComposite);
    }
```

---

## Rank #72 — Stage-1 Pair #32 (`same_package`)

| Metrik | Nilai |
| :--- | :--- |
| `clone_prob` | **0.951624** (`prob_ab=0.968020`, `prob_ba=0.935228`) |
| `prob_diff` | `0.032792` |
| `semantic_sim` (Stage-1) | `0.7754` |
| `token_jaccard` (Type-2) | `0.4465` |
| `token_seq_ratio` (Type-2) | `0.4078` |
| `scope` | `same_package` |
| `return_type` | `void` |

### Metode A — `XYLineAndShapeRenderer.drawPrimaryLineAsPath`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/XYLineAndShapeRenderer.java:865-904` (`33` baris efektif)
- **Signature**: `protected void drawPrimaryLineAsPath(XYItemRendererState state, Graphics2D g2, XYPlot plot, XYDataset dataset, int pass, int series, int item, ValueAxis domainAxis, ValueAxis rangeAxis, Rectangle2D dataArea)`

```java
    protected void drawPrimaryLineAsPath(XYItemRendererState state,
            Graphics2D g2, XYPlot plot, XYDataset dataset, int pass,
            int series, int item, ValueAxis domainAxis, ValueAxis rangeAxis,
            Rectangle2D dataArea) {

        RectangleEdge xAxisLocation = plot.getDomainAxisEdge();
        RectangleEdge yAxisLocation = plot.getRangeAxisEdge();

        // get the data point...
        double x1 = dataset.getXValue(series, item);
        double y1 = dataset.getYValue(series, item);
        double transX1 = domainAxis.valueToJava2D(x1, dataArea, xAxisLocation);
        double transY1 = rangeAxis.valueToJava2D(y1, dataArea, yAxisLocation);

        State s = (State) state;
        // update path to reflect latest point
        if (!Double.isNaN(transX1) && !Double.isNaN(transY1)) {
            float x = (float) transX1;
            float y = (float) transY1;
            PlotOrientation orientation = plot.getOrientation();
            if (orientation == PlotOrientation.HORIZONTAL) {
                x = (float) transY1;
                y = (float) transX1;
            }
            if (s.isLastPointGood()) {
                s.seriesPath.lineTo(x, y);
            }
            else {
                s.seriesPath.moveTo(x, y);
            }
            s.setLastPointGood(true);
        } else {
            s.setLastPointGood(false);
        }
        // if this is the last item, draw the path ...
        if (item == s.getLastItemIndex()) {
            // draw path
            drawFirstPassShape(g2, pass, series, item, s.seriesPath);
        }
    }
```

### Metode B — `XYShapeRenderer.drawItem`
- **Lokasi**: `src/main/java/org/jfree/chart/renderer/xy/XYShapeRenderer.java:414-490` (`65` baris efektif)
- **Signature**: `@Override public void drawItem(Graphics2D g2, XYItemRendererState state, Rectangle2D dataArea, PlotRenderingInfo info, XYPlot plot, ValueAxis domainAxis, ValueAxis rangeAxis, XYDataset dataset, int series, int item, CrosshairState crosshairState, int pass)`

```java
    @Override
    public void drawItem(Graphics2D g2, XYItemRendererState state,
            Rectangle2D dataArea, PlotRenderingInfo info, XYPlot plot,
            ValueAxis domainAxis, ValueAxis rangeAxis, XYDataset dataset,
            int series, int item, CrosshairState crosshairState, int pass) {

        Shape hotspot;
        EntityCollection entities = null;
        if (info != null) {
            entities = info.getOwner().getEntityCollection();
        }

        double x = dataset.getXValue(series, item);
        double y = dataset.getYValue(series, item);
        if (Double.isNaN(x) || Double.isNaN(y)) {
            // can't draw anything
            return;
        }

        double transX = domainAxis.valueToJava2D(x, dataArea,
                plot.getDomainAxisEdge());
        double transY = rangeAxis.valueToJava2D(y, dataArea,
                plot.getRangeAxisEdge());

        PlotOrientation orientation = plot.getOrientation();

        // draw optional guide lines
        if ((pass == 0) && this.guideLinesVisible) {
            g2.setStroke(this.guideLineStroke);
            g2.setPaint(this.guideLinePaint);
            if (orientation == PlotOrientation.HORIZONTAL) {
                g2.draw(new Line2D.Double(transY, dataArea.getMinY(), transY,
                        dataArea.getMaxY()));
                g2.draw(new Line2D.Double(dataArea.getMinX(), transX,
                        dataArea.getMaxX(), transX));
            } else {
                g2.draw(new Line2D.Double(transX, dataArea.getMinY(), transX,
                        dataArea.getMaxY()));
                g2.draw(new Line2D.Double(dataArea.getMinX(), transY,
                        dataArea.getMaxX(), transY));
            }
        } else if (pass == 1) {
            Shape shape = getItemShape(series, item);
            if (orientation == PlotOrientation.HORIZONTAL) {
                shape = ShapeUtils.createTranslatedShape(shape, transY,
                        transX);
            } else if (orientation == PlotOrientation.VERTICAL) {
                shape = ShapeUtils.createTranslatedShape(shape, transX,
                        transY);
            }
            hotspot = shape;
            if (shape.intersects(dataArea)) {
                //if (getItemShapeFilled(series, item)) {
                    g2.setPaint(getPaint(dataset, series, item));
                    g2.fill(shape);
               //}
                if (this.drawOutlines) {
                    if (getUseOutlinePaint()) {
                        g2.setPaint(getItemOutlinePaint(series, item));
                    } else {
                        g2.setPaint(getItemPaint(series, item));
                    }
                    g2.setStroke(getItemOutlineStroke(series, item));
                    g2.draw(shape);
                }
            }
            
            int datasetIndex = plot.indexOf(dataset);
            updateCrosshairValues(crosshairState, x, y, datasetIndex,
                    transX, transY, orientation);

            // add an entity for the item...
            if (entities != null) {
                addEntity(entities, hotspot, dataset, series, item, 0.0, 0.0);
            }
        }
    }
```
